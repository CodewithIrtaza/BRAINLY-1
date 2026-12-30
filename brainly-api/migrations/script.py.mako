# Brainly migration template (raw SQL files).
# Each versions/NNN_name.py executes the matching migrations/NNN_name.sql.

"""${message}"""

revision = ${repr(up_revision)}
down_revision = ${repr(down_revision)}
branch_labels = ${repr(branch_labels)}
depends_on = ${repr(depends_on)}

from pathlib import Path

from alembic import op

_SQL_PATH = Path(__file__).resolve().parent.parent / f"{revision}.sql"


def _read_sql() -> str:
    return _SQL_PATH.read_text(encoding="utf-8")


def upgrade() -> None:
    op.execute(_read_sql())


def downgrade() -> None:
    pass
