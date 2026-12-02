from fastapi import Request
from sqlalchemy import text

from app.core.errors import AppError


def get_clock(request: Request):
    return request.app.state.clock


def get_storage(request: Request):
    return request.app.state.storage


def check_mode(locked_settings, expected: str):
    """Call after lock_business inside the same write transaction."""
    if locked_settings['mode'] != expected:
        raise AppError('MODE_REJECTED', 'Tindakan tidak tersedia pada mode aplikasi saat ini.', 409)

def start_operations(db, settings, request, manager_id, first_date):
    """Called under the business lock, within the first confirmed write."""
    if settings['mode'] == 'ACTIVE':
        return settings
    if db.scalar(text("SELECT EXISTS(SELECT FROM kamartha.initialization_records WHERE state <> 'FINALIZED')")):
        raise AppError('OPENING_DRAFT_PENDING', 'Ada draft lama yang perlu ditinjau sebelum transaksi pertama.', 409)
    cutover = settings['cutover_date'] or min(first_date, request.app.state.clock.today())
    return db.execute(text("""UPDATE kamartha.app_settings SET mode='ACTIVE',cutover_date=:cutover,
        finalized_at=:now,finalized_by=:manager,version=version+1 WHERE id=1 RETURNING *"""),
        {'cutover': cutover, 'now': request.app.state.clock.now(), 'manager': manager_id}).mappings().one()
