"""Start the persistent presentation PostgreSQL cluster on loopback (Ctrl+C to stop)."""
import hashlib
import hmac
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import time

from dotenv import dotenv_values
import psycopg
from psycopg import sql
from sqlalchemy.engine import URL

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'scratch' / 'presentation-postgres' / 'data'
PORT = 55432


def urls(secret):
    if not secret or len(secret) < 32:
        raise ValueError('LOCAL_IP_HASH_SECRET belum siap.')
    def url(role):
        password = hmac.new(secret.encode(), ('presentation-pg-v1/' + role).encode(),
                            hashlib.sha256).hexdigest()
        return URL.create('postgresql+psycopg', username=role, password=password,
                          host='127.0.0.1', port=PORT, database='postgres')
    return url('kamartha_demo_owner'), url('kamartha_runtime')


def main():
    owner, runtime = urls(dotenv_values(ROOT / 'backend' / '.env').get('LOCAL_IP_HASH_SECRET'))
    binaries = Path(os.environ.get('PG_BIN', r'C:\Program Files\PostgreSQL\17\bin'))
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', PORT))
    DATA.parent.mkdir(parents=True, exist_ok=True)
    if not DATA.exists():
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as pw:
            pw.write(owner.password)
        try:
            subprocess.run([binaries / ('initdb.exe' if os.name == 'nt' else 'initdb'), '-D', DATA, '-U', owner.username,
                            '--auth=scram-sha-256', '--encoding=UTF8', '--locale=C',
                            '--pwfile=' + pw.name], check=True, stdout=subprocess.DEVNULL)
        finally:
            Path(pw.name).unlink()
    if not (DATA / 'PG_VERSION').is_file():
        raise RuntimeError('Direktori PostgreSQL demo belum lengkap. Periksa sebelum melanjutkan.')

    with (DATA.parent / 'postgres.log').open('ab') as log:
        server = subprocess.Popen([binaries / ('postgres.exe' if os.name == 'nt' else 'postgres'), '-D', DATA, '-h', '127.0.0.1',
                                   '-p', str(PORT)], stdout=log, stderr=log)
    try:
        deadline = time.monotonic() + 35
        while True:
            if server.poll() is not None or time.monotonic() >= deadline:
                raise RuntimeError('PostgreSQL demo gagal mulai.')
            try:
                db = psycopg.connect(host=owner.host, port=PORT, dbname='postgres',
                                     user=owner.username, password=owner.password, connect_timeout=2)
                break
            except psycopg.OperationalError:
                time.sleep(.25)
        with db:
            if Path(db.execute('SHOW data_directory').fetchone()[0]).resolve() != DATA.resolve():
                raise RuntimeError('Lokasi cluster demo tidak cocok.')
            if not db.execute('SELECT 1 FROM pg_roles WHERE rolname=%s', (runtime.username,)).fetchone():
                db.execute(sql.SQL('CREATE ROLE {} LOGIN PASSWORD {}').format(
                    sql.Identifier(runtime.username), sql.Literal(runtime.password)))
        print('PostgreSQL presentasi siap di loopback 55432. Ctrl+C untuk berhenti.', flush=True)
        while server.poll() is None:
            time.sleep(1)
    finally:
        if server.poll() is None:
            subprocess.run([binaries / ('pg_ctl.exe' if os.name == 'nt' else 'pg_ctl'), '-D', DATA, '-m', 'fast', '-w', 'stop'],
                           check=True, stdout=subprocess.DEVNULL)
            server.wait(timeout=15)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        pass
    except Exception as error:
        raise SystemExit(f'PostgreSQL demo gagal ({type(error).__name__}).')
