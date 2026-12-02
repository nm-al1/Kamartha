"""Enable separate staff identities without reassigning existing business records."""
from alembic import op

revision = '0010_staff_accounts'
down_revision = '0009_fonnte_queue'
branch_labels = depends_on = None


def upgrade():
    op.execute("""
        ALTER TABLE kamartha.managers DROP CONSTRAINT managers_singleton_key_key,
            ADD COLUMN auth_subject TEXT UNIQUE,
            ADD COLUMN is_staff_admin BOOLEAN NOT NULL DEFAULT false;
        CREATE UNIQUE INDEX managers_single_legacy_account ON kamartha.managers(singleton_key)
            WHERE auth_subject IS NULL;
    """)


def downgrade():
    raise RuntimeError('Akun staf dan riwayatnya harus dipertahankan.')
