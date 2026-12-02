"""Excel exchange for operational data, independent of the legacy preparation wizard."""
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

from fastapi import APIRouter, Depends, Request, Response, UploadFile
from sqlalchemy import text

from app.core.errors import AppError
from app.core.idempotency import BusinessRequest, payload_hash
from app.deps import start_operations
from app.db.session import lock_business, open_session
from app.modules.auth.router import envelope
from app.modules.auth.service import require_manager
from app.modules.billing.service import invoice_rows
from app.modules.initialization.import_excel import INPUT_COLUMNS, MAX_FILE, NS, plan_import, read_workbook, save_import
from app.modules.initialization.schemas import ExcelImportInput, OpeningRecord
from app.modules.initialization.service import materialize

router = APIRouter(prefix='/excel', tags=['excel'])
MIME = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
TEMPLATE = Path(__file__).resolve().parents[4] / 'docs/templates/KAMARTHA-template-data-lama-v2.xlsx'


def project(db, settings, today, tables):
    settings = dict(settings, cutover_date=today)
    # Exported IDs allow an unchanged operational contract to be skipped on reimport.
    stored = export_tables(db, today)
    contract_sheets = ('Kontrak', 'Penempatan', 'Sisa tagihan awal')

    def grouped(rows, width):
        groups = {}
        for row in rows:
            if row:
                values = tuple('' if v is None else str(v) for v in row[:width])
                groups.setdefault(values[0], []).append(values)
        return {key: sorted(values) for key, values in groups.items()}

    actual = {name: grouped(stored[name], INPUT_COLUMNS[name]) for name in contract_sheets}
    incoming = {name: grouped(tables.get(name, []), INPUT_COLUMNS[name]) for name in contract_sheets}
    identical = {key for key in actual['Kontrak'] if all(
        actual[name].get(key) == incoming[name].get(key) for name in contract_sheets)}
    stored_people = grouped(stored['Penghuni'], INPUT_COLUMNS['Penghuni'])
    incoming_people = grouped(tables.get('Penghuni', []), INPUT_COLUMNS['Penghuni'])
    identical = {key for key in identical if all(
        stored_people.get(row[1]) == incoming_people.get(row[1])
        for row in actual['Penempatan'].get(key, [])
    )}
    filtered = {name: [([None] * len(row) if row and str(row[0]) in identical else row)
                       for row in rows] if name in contract_sheets else rows for name, rows in tables.items()}
    result, changes = plan_import(db, settings, today, filtered, exchange=True)
    result['tables'] = tables
    result['preview_hash'] = payload_hash([result['preview_hash'], tables])
    for row, values in enumerate(tables['Kontrak'], 2):
        if values and str(values[0]) in identical:
            result['items'].append({'sheet': 'Kontrak', 'row': row, 'label': str(values[0]), 'status': 'EXISTING'})
    for item in changes[2]:
        data = item['draft_data']
        conflict = db.scalar(text("""
            SELECT EXISTS(SELECT FROM kamartha.leases l WHERE
                (l.room_id=:room AND (l.starts_on < :end AND l.effective_ends_on > :start
                 OR EXISTS (SELECT FROM kamartha.occupancies o WHERE o.lease_id=l.id AND o.state='STAYING')))
                OR EXISTS (SELECT FROM kamartha.occupancies o WHERE o.lease_id=l.id
                    AND o.resident_id=ANY(CAST(:residents AS uuid[])) AND o.entered_on < :end
                    AND (o.state='STAYING' OR COALESCE(o.exited_on,l.effective_ends_on) > :start)))
        """), {'room': data['room_id'], 'start': data['starts_on'], 'end': data['ends_on'],
               'residents': [o['resident_id'] for o in data['occupancies']]})
        if conflict:
            row = next(r['row'] for r in result['items'] if r.get('data') == data)
            result['errors'].append({'sheet': 'Kontrak', 'row': row, 'message': 'Kamar atau penghuni bertumpuk dengan kontrak tercatat.'})
    result['can_import'] = not result['errors']
    return result, changes


@router.post('/preview')
def preview(request: Request, file: UploadFile, manager=Depends(require_manager)):
    tables = read_workbook(file.file.read(MAX_FILE + 1))
    with open_session(request) as db, db.begin():
        result, _ = project(db, lock_business(db), request.app.state.clock.today(), tables)
    return envelope(request, result)


@router.post('/confirm')
def confirm(request: Request, payload: ExcelImportInput, manager=Depends(require_manager)):
    with open_session(request) as db, db.begin():
        settings = lock_business(db)
        command = BusinessRequest(db, request, manager, 'excel.confirm', payload.model_dump())
        previous = command.previous()
        if previous is not None:
            return envelope(request, previous)
        today = request.app.state.clock.today()
        result, changes = project(db, settings, today, payload.tables)
        if result['preview_hash'] != payload.preview_hash or not result['can_import']:
            raise AppError('IMPORT_INVALID', 'Periksa konflik dan ulangi pratinjau sebelum menyimpan.', 409)
        if any(changes):
            start_operations(db, settings, request, manager['manager_id'], today)
        saved = save_import(db, manager['manager_id'], changes)
        for item in changes[2]:
            draft = db.execute(text('SELECT id FROM kamartha.initialization_records WHERE client_record_key=:key'),
                               {'key': item['client_record_key']}).mappings().one()
            record = OpeningRecord.model_validate(item['draft_data'])
            package = db.execute(text('SELECT * FROM kamartha.packages WHERE id=:id'), {'id': record.package_id}).mappings().one()
            materialize(db, [(draft, record, package)], manager['manager_id'])
        saved = command.save(saved)
    return envelope(request, saved)


def export_tables(db, today):
    queries = {
        'Kamar': 'SELECT number FROM kamartha.rooms ORDER BY number',
        'Penghuni': 'SELECT id,name,identity_type,identity_number,whatsapp_number,notes FROM kamartha.residents ORDER BY id',
        'Kontrak': """SELECT l.id,r.number,l.occupant_type_snapshot,l.period_months_snapshot,l.starts_on,l.effective_ends_on,l.period_price_snapshot
            FROM kamartha.leases l JOIN kamartha.rooms r ON r.id=l.room_id ORDER BY l.id""",
        'Penempatan': """SELECT o.lease_id,o.resident_id,CASE WHEN o.id=(SELECT h.occupancy_id FROM kamartha.responsible_history h
            WHERE h.lease_id=o.lease_id ORDER BY h.valid_from DESC,h.id DESC LIMIT 1) THEN 'Ya' ELSE 'Tidak' END,
            o.entered_on,CASE WHEN o.state='STAYING' THEN 'Tinggal' ELSE 'Keluar' END,o.exited_on,
            CASE WHEN o.exit_date_unknown THEN 'Ya' ELSE 'Tidak' END FROM kamartha.occupancies o ORDER BY o.lease_id,o.entered_on,o.id""",
    }
    tables = {name: list(db.execute(text(sql))) for name, sql in queries.items()}
    invoices, _ = invoice_rows(db, today=today)
    tables['Sisa tagihan awal'] = [(i['lease_id'], i['period_start'], i['due_on'], i['amount'], i['remaining'])
                                    for i in invoices if i['status'] != 'CANCELLED']
    return tables


@router.get('/export')
def export(request: Request, manager=Depends(require_manager)):
    with open_session(request) as db, db.begin():
        lock_business(db)
        tables = export_tables(db, request.app.state.clock.today())
    if any(len(rows) > 200 for rows in tables.values()):
        raise AppError('EXPORT_LIMIT', 'Jumlah data melebihi kapasitas template v2 (200 baris per sheet).', 422)
    output = BytesIO()
    with ZipFile(TEMPLATE) as source, ZipFile(output, 'w', ZIP_DEFLATED) as dest:
        sheets = {f'xl/worksheets/sheet{i}.xml': rows for i, rows in enumerate(tables.values(), 3)}
        for name in source.namelist():
            content = source.read(name)
            if name in sheets:
                root = ET.fromstring(content)
                for row, values in zip(root.find(NS + 'sheetData')[1:], sheets[name]):
                    for cell, value in zip(row, values):
                        if value is None:
                            continue
                        formula = cell.find(NS + 'f')
                        if formula is not None:
                            cell.remove(formula)
                        if isinstance(value, int):
                            ET.SubElement(cell, NS + 'v').text = str(value)
                        else:
                            cell.set('t', 'inlineStr')
                            ET.SubElement(ET.SubElement(cell, NS + 'is'), NS + 't').text = str(value)
                content = ET.tostring(root, encoding='utf-8', xml_declaration=True)
            if name == 'xl/worksheets/sheet1.xml':
                root = ET.fromstring(content)
                instructions = {'B2': 'Ekspor data operasional. Untuk impor, buka Menu > Impor dan ekspor Excel.',
                                'B4': 'Tinjau saldo pada tanggal impor yang ditampilkan di pratinjau.',
                                'B21': 'Periksa data dan saldo sebelum mengonfirmasi impor.'}
                for address, instruction in instructions.items():
                    root.find(f'.//{NS}c[@r="{address}"]/{NS}is/{NS}t').text = instruction
                content = ET.tostring(root, encoding='utf-8', xml_declaration=True)
            dest.writestr(name, content)
    return Response(output.getvalue(), media_type=MIME, headers={'Cache-Control': 'no-store',
                    'Content-Disposition': 'attachment; filename="KAMARTHA.xlsx"'})
