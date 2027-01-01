"""Tests for the pg_cron heartbeat migration (T07).

Hermetic: reads migrations/002_pg_cron_heartbeat.sql and asserts it schedules
a `SELECT 1` heartbeat every 6 hours and is idempotent on re-run.
No real Neon connection needed.
"""

from pathlib import Path

SQL_PATH = (
    Path(__file__).resolve().parent.parent.parent / "migrations" / "002_pg_cron_heartbeat.sql"
)


def test_migration_exists():
    assert SQL_PATH.exists(), f"Migration file missing: {SQL_PATH}"


def test_migration_schedules_heartbeat_every_6h():
    sql = SQL_PATH.read_text()
    assert "CREATE EXTENSION IF NOT EXISTS pg_cron" in sql
    assert "cron.schedule" in sql
    assert "heartbeat" in sql
    assert "SELECT 1" in sql
    # every 6 hours: minute 0, hour */6
    assert "0 */6 * * *" in sql, sql


def test_migration_is_idempotent_on_rerun():
    sql = SQL_PATH.read_text()
    assert "cron.unschedule" in sql, sql
    assert "heartbeat" in sql


def test_migration_drops_job_on_downgrade():
    # downgrade path lives in the Alembic revision, not the raw SQL; verify it
    # references cron.unschedule for idempotent removal.
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "002_pg_cron_heartbeat",
        SQL_PATH.parent / "versions" / "002_pg_cron_heartbeat.py",
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert hasattr(module, "downgrade")
    downgrade_source = Path(spec.origin).read_text()
    assert "cron.unschedule" in downgrade_source
