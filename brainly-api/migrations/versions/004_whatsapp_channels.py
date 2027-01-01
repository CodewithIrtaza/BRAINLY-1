"""004_whatsapp_channels

Revision ID: 004_whatsapp_channels
Revises: 003_subscriptions
Create Date: 2027-01-01 00:00:00

Creates the whatsapp_channels table (org_id FK + RLS) used to store
connected WhatsApp Business numbers per org.
"""

from pathlib import Path

from alembic import op

# revision identifiers, used by Alembic.
revision = "004_whatsapp_channels"
down_revision = "003_subscriptions"
branch_labels = None
depends_on = None

_SQL_PATH = Path(__file__).resolve().parent.parent / "004_whatsapp_channels.sql"


def _read_sql() -> str:
    return _SQL_PATH.read_text(encoding="utf-8")


def upgrade() -> None:
    op.execute(_read_sql())


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS whatsapp_channels;")
