"""003_subscriptions

Revision ID: 003_subscriptions
Revises: 002_pg_cron_heartbeat
Create Date: 2027-01-01 00:00:00

Creates the subscriptions table (org_id FK + RLS) used to record
Polar / XPay subscriptions granted via verified webhooks.
"""

from pathlib import Path

from alembic import op

# revision identifiers, used by Alembic.
revision = "003_subscriptions"
down_revision = "002_pg_cron_heartbeat"
branch_labels = None
depends_on = None

_SQL_PATH = Path(__file__).resolve().parent.parent / "003_subscriptions.sql"


def _read_sql() -> str:
    return _SQL_PATH.read_text(encoding="utf-8")


def upgrade() -> None:
    op.execute(_read_sql())


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS subscriptions;")
