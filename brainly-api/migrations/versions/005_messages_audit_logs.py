"""005_messages_audit_logs

Revision ID: 005_messages_audit_logs
Revises: 004_whatsapp_channels
Create Date: 2027-01-01 00:00:00

Creates the messages and audit_logs tables (org_id FK + RLS) used for
conversation messages, answer flagging, and the tamper-evident audit log.
"""

from pathlib import Path

from alembic import op

# revision identifiers, used by Alembic.
revision = "005_messages_audit_logs"
down_revision = "004_whatsapp_channels"
branch_labels = None
depends_on = None

_SQL_PATH = Path(__file__).resolve().parent.parent / "005_messages_audit_logs.sql"


def _read_sql() -> str:
    return _SQL_PATH.read_text(encoding="utf-8")


def upgrade() -> None:
    op.execute(_read_sql())


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS audit_logs; DROP TABLE IF EXISTS messages;")
