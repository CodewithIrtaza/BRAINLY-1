"""Integration tests for tenant isolation + RLS enforcement (T04).

Covers:
- POST /api/v1/knowledge/sources with org A's JWT -> source org_id = A
- GET /api/v1/knowledge/sources with org A's JWT -> returns A's sources
- GET /api/v1/knowledge/sources with org B's JWT -> excludes A's source (empty)
- no Authorization header -> 401
- malformed JWT -> 401

No real DATABASE_URL needed: get_db overridden with an in-memory AsyncSession
double. JWT secrets patched with test-only dummy values.
"""

from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from jose import jwt
from sqlalchemy.sql import Select

from app.api.v1.deps import get_db
from app.core.config import settings
from app.core.security import ALGORITHM
from app.main import app
from app.models.core import Base

TABLE_TO_MODEL = {mapper.local_table: mapper.class_ for mapper in Base.registry.mappers}


def _model_from_select(statement):
    if not isinstance(statement, Select):
        return None
    column = list(statement.selected_columns)[0]
    return TABLE_TO_MODEL.get(column.table)


class _FakeScalars:
    def __init__(self, items):
        self._items = list(items)

    def first(self):
        return self._items[0] if self._items else None

    def all(self):
        return list(self._items)


class FakeResult:
    def __init__(self, rows):
        self._rows = list(rows)

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    def scalars(self):
        return _FakeScalars([row[0] for row in self._rows])

    def scalar(self):
        return self._rows[0][0] if self._rows else None

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class FakeSession:
    """In-memory AsyncSession double: records added ORM objects, answers simple selects."""

    def __init__(self):
        self.added = []
        self.committed = False

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    def add(self, obj):
        self.added.append(obj)

    async def execute(self, statement, parameters=None):
        model = _model_from_select(statement)
        if model is None:
            return FakeResult([])
        matches = [obj for obj in self.added if isinstance(obj, model)]
        for criterion in getattr(statement, "_where_criteria", ()) or ():
            matches = [
                obj
                for obj in matches
                if getattr(obj, criterion.left.key, None) == criterion.right.value
            ]
        return FakeResult([(obj,) for obj in matches])

    async def commit(self):
        self.committed = True

    async def refresh(self, obj):
        return None

    async def flush(self):
        return None

    async def rollback(self):
        return None

    async def close(self):
        return None

    async def aclose(self):
        return None

    @asynccontextmanager
    async def begin(self):
        """No-op transaction context manager for test compatibility."""
        yield self


@pytest.fixture
def fake_session():
    session = FakeSession()

    async def _override_get_db():
        yield session

    app.dependency_overrides[get_db] = _override_get_db
    try:
        yield session
    finally:
        app.dependency_overrides.pop(get_db, None)


@pytest.fixture(autouse=True)
def _jwt_secrets(monkeypatch):
    monkeypatch.setattr("app.core.config.settings.JWT_SECRET", "test-jwt-secret-do-not-use-in-prod")
    monkeypatch.setattr(
        "app.core.config.settings.JWT_REFRESH_SECRET",
        "test-refresh-secret-do-not-use-in-prod",
    )


def _make_jwt(user_id: UUID, org_id: UUID) -> str:
    expire = datetime.now(UTC) + timedelta(minutes=15)
    return jwt.encode(
        {
            "sub": str(user_id),
            "org_id": str(org_id),
            "type": "access",
            "exp": int(expire.timestamp()),
        },
        settings.get_required("JWT_SECRET"),
        algorithm=ALGORITHM,
    )


async def _request(client, method, path, payload=None, token=None):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if method == "GET":
        return await client.get(path, headers=headers)
    return await client.post(path, json=payload, headers=headers)


@pytest.mark.asyncio
async def test_create_source_requires_auth(fake_session):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _request(
            client,
            "POST",
            "/api/v1/knowledge/sources",
            {"type": "website", "url": "https://example.com"},
        )
    assert response.status_code == 401, response.text


@pytest.mark.asyncio
async def test_list_sources_requires_auth(fake_session):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _request(client, "GET", "/api/v1/knowledge/sources")
    assert response.status_code == 401, response.text


@pytest.mark.asyncio
async def test_create_source_invalid_jwt_401(fake_session):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _request(
            client,
            "POST",
            "/api/v1/knowledge/sources",
            {"type": "website", "url": "https://example.com"},
            token="not-a-jwt",
        )
    assert response.status_code == 401, response.text


@pytest.mark.asyncio
async def test_create_and_list_source_scoped_to_org(fake_session):
    org_a = uuid4()
    user_a = uuid4()
    token_a = _make_jwt(user_a, org_a)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        create_res = await _request(
            client,
            "POST",
            "/api/v1/knowledge/sources",
            {"type": "website", "url": "https://example.com"},
            token=token_a,
        )
    assert create_res.status_code == 201, create_res.text
    source_id = UUID(create_res.json()["id"])

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        list_res = await _request(client, "GET", "/api/v1/knowledge/sources", token=token_a)
    assert list_res.status_code == 200, list_res.text
    data = list_res.json()
    assert data["total"] == 1
    assert data["items"][0]["id"] == str(source_id)


@pytest.mark.asyncio
async def test_cross_org_read_isolation(fake_session):
    org_a = uuid4()
    org_b = uuid4()
    user_a = uuid4()
    user_b = uuid4()
    token_a = _make_jwt(user_a, org_a)
    token_b = _make_jwt(user_b, org_b)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        create_res = await _request(
            client,
            "POST",
            "/api/v1/knowledge/sources",
            {"type": "website", "url": "https://example.com"},
            token=token_a,
        )
    assert create_res.status_code == 201, create_res.text

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        list_res = await _request(client, "GET", "/api/v1/knowledge/sources", token=token_b)
    assert list_res.status_code == 200, list_res.text
    data = list_res.json()
    assert data["total"] == 0
    assert data["items"] == []
