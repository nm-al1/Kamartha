"""Store the WhatsApp number supplied for staff approval."""
from alembic import op

revision = '0011_staff_whatsapp'
down_revision = '0010_staff_accounts'
branch_labels = depends_on = None


def upgrade():
    op.execute("""
        ALTER TABLE kamartha.managers ADD COLUMN staff_whatsapp_number TEXT UNIQUE
            CHECK (staff_whatsapp_number ~ '^[+]628[0-9]{7,12}$');
    """)


def downgrade():
    raise RuntimeError('Kontak akun staf harus dipertahankan.')
