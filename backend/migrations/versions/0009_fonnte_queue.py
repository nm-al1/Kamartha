"""Distinguish provider queue acceptance from WhatsApp acknowledgments."""
from alembic import op

revision = '0009_fonnte_queue'
down_revision = '0008_whatsapp_reminders'
branch_labels = depends_on = None


def upgrade():
    op.execute("""
        ALTER TABLE kamartha.whatsapp_reminders DROP CONSTRAINT whatsapp_reminders_status_check;
        ALTER TABLE kamartha.whatsapp_reminders ADD CONSTRAINT whatsapp_reminders_status_check
        CHECK (status IN ('SENDING','SENT','UNKNOWN','FAILED','ACCEPTED'));
    """)


def downgrade():
    raise RuntimeError('Riwayat antrean Fonnte harus dipertahankan.')
