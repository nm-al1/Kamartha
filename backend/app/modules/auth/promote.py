"""Promote a verified staff UUID on a local, loopback presentation database."""
import argparse
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.engine import make_url

from app.core.config import Settings
from app.db.session import make_engine


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('staff_id', type=UUID)
    args = parser.parse_args()
    settings = Settings()
    if settings.app_profile != 'local' or not settings.database_url:
        parser.error('Pilih database demo lokal.')
    if make_url(settings.database_url.get_secret_value()).host not in ('127.0.0.1', 'localhost', '::1'):
        parser.error('Perintah ini hanya mendukung PostgreSQL loopback.')
    engine = make_engine(settings)
    with engine.begin() as db:
        updated = db.execute(text("""UPDATE kamartha.managers SET is_active=true,is_staff_admin=true
            WHERE id=:id RETURNING id"""), {'id': args.staff_id}).first()
        if updated is None:
            parser.error('UUID akun tidak ditemukan.')
    engine.dispose()
    print('Akses admin diberikan.')


if __name__ == '__main__':
    main()
