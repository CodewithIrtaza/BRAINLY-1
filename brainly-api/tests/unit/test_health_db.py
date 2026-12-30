"""Tests for the database health check (T01).

Covers the /healthz contract and the db_health() behaviour:
- reachable DB  -> db:"connected"
- unreachable DB -> db:"disconnected" (never 500)
- DATABASE_URL unset -> db:"disconnected"
"""

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


class _FakeResult:
    """Result of a fake session.execute() that succeeds."""

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False


class _FakeSession:
    """Fake AsyncSession whose execute() succeeds (SELECT 1 returns a row)."""

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    async def execute(self, statement, parameters=None):
        return _FakeResult()


class _FailingSession:
    """Fake AsyncSession whose execute() raises."""

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    async def execute(self, statement, parameters=None):
        raise RuntimeError("connection refused")


class _FakeSessionContext:
    """Async context manager yielding a fake session."""

    def __init__(self, session):
        self._session = session

    async def __aenter__(self):
        return self._session

    async def __aexit__(self, *args):
        return False


@pytest.mark.asyncio
async def test_db_health_connected(monkeypatch):
    """db_health() returns "connected" when SELECT 1 succeeds."""
    from app.core.database import db_health

    monkeypatch.setattr(
        "app.core.database.get_session_context",
        lambda: _FakeSessionContext(_FakeSession()),
    )
    assert await db_health() == "connected"


@pytest.mark.asyncio
async def test_db_health_disconnected_on_query_error(monkeypatch):
    """db_health() returns "disconnected" when the query fails."""
    from app.core.database import db_health

    monkeypatch.setattr(
        "app.core.database.get_session_context",
        lambda: _FakeSessionContext(_FailingSession()),
    )
    assert await db_health() == "disconnected"


@pytest.mark.asyncio
async def test_db_health_disconnected_when_no_database_url(monkeypatch):
    """db_health() returns "disconnected" when DATABASE_URL is unset (never 500)."""
    from app.core import database
    from app.core.database import db_health

    monkeypatch.setattr(database.settings, "DATABASE_URL", "")
    monkeypatch.setattr(database, "_engine", None)
    monkeypatch.setattr(database, "_async_session_factory", None)
    assert await db_health() == "disconnected"


@pytest.mark.asyncio
async def test_healthz_route_shape():
    """GET /healthz returns 200 with the contract shape."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/healthz")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["version"] == "1.0.0"
    assert data["db"] in ("connected", "disconnected")


@pytest.mark.asyncio
async def test_healthz_route_connected_with_fake_session(monkeypatch):
    """GET /healthz returns db:"connected" when the session succeeds (fake DB)."""
    from app.core import database

    def _fake_context():
        return _FakeSessionContext(_FakeSession())

    monkeypatch.setattr(database, "get_session_context", _fake_context)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/healthz")

    assert response.status_code == 200
    assert response.json()["db"] == "connected"
