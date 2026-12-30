"""001_init

Revision ID: 001_init
Revises:
Create Date: 2026-12-30 00:00:00

Creates users, organizations, knowledge_sources, document_chunks with RLS
by executing migrations/001_init.sql.
"""

from pathlib import Path

from alembic import op

# revision identifiers, used by Alembic.
revision = "001_init"
down_revision = None
branch_labels = None
depends_on = None

_SQL_PATH = Path(__file__).resolve().parent.parent / "001_init.sql"


def _read_sql() -> str:
    return _SQL_PATH.read_text(encoding="utf-8")


def upgrade() -> None:
    op.execute(_read_sql())


def downgrade() -> None:
    op.execute(
        """
        DROP TABLE IF EXISTS document_chunks;
        DROP TABLE IF EXISTS knowledge_sources;
        DROP TABLE IF EXISTS organizations;
        DROP TABLE IF EXISTS users;
        DROP EXTENSION IF EXISTS vector;
        """
    )
