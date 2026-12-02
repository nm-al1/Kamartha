"""Run an isolated local demo without resetting any existing database."""
import argparse
from datetime import date
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / 'backend'
sys.path.insert(0, str(BACKEND))


def validate_database(name, allow_test=False):
    if allow_test and name == 'kamartha_test':
        return name
    if not re.fullmatch(r'kamartha_demo(?:_[a-z0-9]+)*', name):
        raise ValueError('Nama database demo harus diawali kamartha_demo.')
    return name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--portable', action='store_true', help='Gunakan cluster lokal ops/presentation_pg.py.')
    parser.add_argument('--database', default='kamartha_demo')
    parser.add_argument('--port', type=int, default=8000)
    parser.add_argument('--allow-test-database', action='store_true',
                        help='Izinkan kamartha_test hanya bila kosong dan tidak ada data.')
    parser.add_argument('--reuse-test-database', action='store_true',
                        help='Pakai ulang kamartha_test yang sudah berisi akun demo.')
    parser.add_argument('--origin', default='http://localhost:8080',
                        help='Origin frontend yang diizinkan, misalnya http://localhost:8081.')
    parser.add_argument('--fonnte', action='store_true', help='Aktifkan pengiriman Fonnte di database demo.')
    parser.add_argument('--worker', action='store_true', help='Jalankan penjadwal Fonnte untuk database demo.')
    parser.add_argument('--worker-date', type=date.fromisoformat, metavar='YYYY-MM-DD',
                        help='Proses satu tanggal uji, lalu berhenti. Dapat mengirim pesan nyata.')
    args = parser.parse_args()
    if args.worker_date and not args.worker:
        parser.error('--worker-date memerlukan --worker')
    if args.worker and not args.fonnte:
        parser.error('--worker memerlukan --fonnte')
    if args.fonnte and args.allow_test_database:
        parser.error('Fonnte hanya untuk database kamartha_demo*')
    if args.reuse_test_database and not args.allow_test_database:
        raise ValueError('--reuse-test-database memerlukan --allow-test-database.')
    database = validate_database(
        args.database, args.allow_test_database or args.reuse_test_database)
    if not 1024 <= args.port <= 65535:
        raise ValueError('Port demo tidak sah.')

    from alembic import command
    from alembic.config import Config
    from dotenv import dotenv_values
    from psycopg import sql
    from sqlalchemy import create_engine, text
    from sqlalchemy.engine import make_url
    from sqlalchemy.pool import NullPool
    import uvicorn

    from app.core.config import Settings
    from app.core.security import hash_password
    from app.main import create_app

    values = dotenv_values(BACKEND / '.env')
    if args.portable:
        from presentation_pg import urls
        owner, runtime = urls(values.get('LOCAL_IP_HASH_SECRET'))
    else:
        owner = make_url(values['LOCAL_MIGRATION_DATABASE_URL'])
        runtime = make_url(values['LOCAL_DATABASE_URL'])
    if owner.host not in ('localhost', '127.0.0.1', '::1'):
        raise ValueError('Demo hanya boleh memakai PostgreSQL lokal.')
    if (runtime.host not in ('localhost', '127.0.0.1', '::1')
            or (runtime.port or 5432) != (owner.port or 5432)):
        raise ValueError('Host dan port runtime harus sama dengan database lokal pemilik.')
    if runtime.username != 'kamartha_runtime':
        raise ValueError('Demo memerlukan role kamartha_runtime yang sudah dikonfigurasi.')

    admin = create_engine(owner.set(database='postgres'), isolation_level='AUTOCOMMIT',
                          poolclass=NullPool, hide_parameters=True)
    try:
        with admin.connect() as db:
            exists = db.scalar(text('SELECT 1 FROM pg_database WHERE datname=:name'), {'name': database})
            if database == 'kamartha_test':
                if not exists:
                    raise ValueError('Database kamartha_test tidak ditemukan.')
            elif not exists:
                if args.worker:
                    raise ValueError('Siapkan database demo sebelum menjalankan worker.')
                db.exec_driver_sql(sql.SQL('CREATE DATABASE {}').format(sql.Identifier(database)).as_string())
    finally:
        admin.dispose()

    engine = create_engine(owner.set(database=database), poolclass=NullPool, hide_parameters=True)
    if database == 'kamartha_test' and not args.reuse_test_database:
        try:
            with engine.connect() as db:
                run_tables = db.scalar(text("""
                    SELECT count(*) FROM pg_tables
                    WHERE schemaname='public' AND tablename <> 'alembic_version'
                """))
                has_managers = db.scalar(text(
                    "SELECT to_regclass('kamartha.managers') IS NOT NULL"))
                managers = db.scalar(text('SELECT count(*) FROM kamartha.managers')) if has_managers else 0
                if run_tables or managers:
                    raise ValueError('kamartha_test berisi data; demo tidak akan menghapus data.')
        finally:
            engine.dispose()
        engine = create_engine(owner.set(database=database), poolclass=NullPool, hide_parameters=True)

    engine = create_engine(owner.set(database=database), poolclass=NullPool, hide_parameters=True)
    try:
        with engine.begin() as db:
            if not args.worker:
                os.environ['MIGRATION_DATABASE_URL'] = owner.set(database=database).render_as_string(hide_password=False)
                config = Config(str(BACKEND / 'alembic.ini'))
                config.set_main_option('script_location', str(BACKEND / 'migrations'))
                config.attributes['connection'] = db
                command.upgrade(config, 'head')
                db.exec_driver_sql((ROOT / 'ops' / 'grant_runtime.sql').read_text(encoding='utf-8'))
            accounts = db.scalar(text('SELECT count(*) FROM kamartha.managers'))
    finally:
        engine.dispose()

    code = values.get('LOCAL_SETUP_CODE')
    ip_secret = values.get('LOCAL_IP_HASH_SECRET')
    staff_enabled = (os.getenv('STAFF_REGISTRATION_ENABLED') or values.get('STAFF_REGISTRATION_ENABLED') or '').lower() in ('true', '1', 'yes')
    auth_url = os.getenv('KAMARTHA_DEMO_SUPABASE_AUTH_URL')
    auth_key = os.getenv('KAMARTHA_DEMO_SUPABASE_AUTH_KEY')
    if staff_enabled and (not auth_url or not auth_key or
                          urlsplit(auth_url).hostname not in ('localhost', '127.0.0.1', '::1')):
        raise ValueError('Siapkan URL dan key Supabase Auth lokal untuk pendaftaran demo.')
    if not ip_secret or len(ip_secret) < 32:
        raise ValueError('LOCAL_IP_HASH_SECRET wajib tersedia.')
    if not staff_enabled and not code:
        raise ValueError('LOCAL_SETUP_CODE dan LOCAL_IP_HASH_SECRET wajib ada di backend/.env.')

    settings = Settings(
        _env_file=None, app_profile='local', environment='development',
        local_app_origin=args.origin,
        whatsapp_enabled=args.fonnte, whatsapp_provider='fonnte',
        fonnte_token=values.get('FONNTE_TOKEN'),
        whatsapp_allowed_numbers=values.get('WHATSAPP_ALLOWED_NUMBERS') or '',
        whatsapp_demo_invoice_ids=values.get('WHATSAPP_DEMO_INVOICE_IDS') or '',
        whatsapp_allow_demo_date=args.fonnte, whatsapp_hour_wita=9,
        local_database_url=runtime.set(database=database).render_as_string(hide_password=False),
        staff_registration_enabled=staff_enabled,
        setup_code_hash=hash_password(code) if code else None, ip_hash_secret=ip_secret,
        supabase_url=None, supabase_service_key=None,
        supabase_auth_url=auth_url if staff_enabled else None,
        supabase_auth_publishable_key=auth_key if staff_enabled else None,
    )
    print(f'Demo database: {database}; accounts: {accounts}', flush=True)
    if not staff_enabled:
        print(f'Kode setup lokal: baca LOCAL_SETUP_CODE di backend/.env', flush=True)
    print(f'API: http://localhost:{args.port}/api/v1; frontend: {args.origin}', flush=True)
    print('Local demo only. Attachments use temporary FakeStorage. No database is reset.', flush=True)
    if args.fonnte:
        from app.modules.reminders.bridge import reminder_provider
        from app.modules.reminders.service import configuration
        configuration(settings)
        reminder_provider(settings)
    if args.worker:
        from app.modules.reminders.worker import main as run_worker
        run_worker(settings, demo_date=args.worker_date)
        return
    uvicorn.run(create_app(settings), host='127.0.0.1', port=args.port,
                log_level='warning', access_log=False)


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        print(f'Demo gagal dimulai ({type(error).__name__}). Periksa PostgreSQL lokal dan backend/.env; '
              'rincian koneksi tidak ditampilkan.', file=sys.stderr)
        raise SystemExit(1)
