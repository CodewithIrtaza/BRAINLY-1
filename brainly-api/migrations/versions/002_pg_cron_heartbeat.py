"""002_pg_cron_heartbeat

Revision ID: 002_pg_cron_heartbeat
Revises: 001_init
Create Date: 2027-01-01 00:00:00

Schedules a pg_cron heartbeat (`SELECT 1` every 6 hours) so the Neon dev
branch never pauses from inactivity. Idempotent: unschedules any existing
`heartbeat` job before (re)scheduling.
"""

from pathlib import Path

from alembic import op

# revision identifiers, used by Alembic.
revision = "002_pg_cron_heartbeat"
down_revision = "001_init"
branch_labels = None
depends_on = None

_SQL_PATH = Path(__file__).resolve().parent.parent / "002_pg_cron_heartbeat.sql"


def _read_sql() -> str:
    return _SQL_PATH.read_text(encoding="utf-8")


def upgrade() -> None:
    op.execute(_read_sql())


def downgrade() -> None:
    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM cron.job WHERE jobname = 'heartbeat') THEN
                PERFORM cron.unschedule('heartbeat');
            END IF;
        END $$;
        """
    )
