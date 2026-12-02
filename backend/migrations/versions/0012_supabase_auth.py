"""Link managers to independently verified Supabase Auth identities."""
from alembic import op

revision = '0012_supabase_auth'
down_revision = '0011_staff_whatsapp'
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        ALTER TABLE kamartha.managers ADD COLUMN supabase_auth_id uuid UNIQUE,
            ADD CONSTRAINT managers_supabase_phone_required
            CHECK (supabase_auth_id IS NULL OR staff_whatsapp_number IS NOT NULL);
        DROP INDEX kamartha.managers_single_legacy_account;
        CREATE UNIQUE INDEX managers_single_legacy_account ON kamartha.managers(singleton_key)
            WHERE auth_subject IS NULL AND supabase_auth_id IS NULL;
    """)


def downgrade():
    raise RuntimeError('Pertahankan penautan akun. Gunakan prosedur rollback aplikasi.')
