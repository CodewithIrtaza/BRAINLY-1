"""Unit tests for billing portal (T13).

Covers:
- GET /api/v1/billing/portal -> 200 {url} (fake Polar)
- unauthenticated -> 401

No real DATABASE_URL or Polar/XPay key needed: get_db is overridden with an
in-memory AsyncSession double; provider clients are monkeypatched with fakes;
JWT secrets and provider keys are patched with test-only dummy values.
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
from app.models.core import Base, Organization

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


class FakeSession:
    """In-memory AsyncSession double."""

    def __init__(self):
        self.added = []
        self.committed = False

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    def add(self, obj):
        self.added.append(obj)

    async def commit(self):
        self.committed = True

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
def _secrets(monkeypatch):
    monkeypatch.setattr("app.core.config.settings.JWT_SECRET", "test-jwt-secret-do-not-use-in-prod")
    monkeypatch.setattr(
        "app.core.config.settings.JWT_REFRESH_SECRET",
        "test-refresh-secret-do-not-use-in-prod",
    )
    monkeypatch.setattr("app.core.config.settings.POLAR_ACCESS_TOKEN", "test-polar-token")
    monkeypatch.setattr("app.core.config.settings.XPAY_API_KEY", "test-xpay-key")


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


async def _get(client, path, token=None):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return await client.get(path, headers=headers)


class _FakePolarClient:
    async def create_portal_session(self, customer_id, return_url):
        return "https://polar.sh/customer-portal/fake-session"

    async def close(self):
        return None


class _FakeXPayClient:
    async def create_portal_session(self, customer_id, return_url):
        return "https://xpay.postex.com/customer-portal/fake-session"

    async def close(self):
        return None


@pytest.fixture
def fake_polar(monkeypatch):
    from app.services.billing.polar_client import PolarClient

    monkeypatch.setattr(
        PolarClient, "create_portal_session", _FakePolarClient.create_portal_session
    )
    monkeypatch.setattr(PolarClient, "close", _FakePolarClient.close)


@pytest.fixture
def fake_xpay(monkeypatch):
    from app.services.billing.xpay_client import XPayClient

    monkeypatch.setattr(XPayClient, "create_portal_session", _FakeXPayClient.create_portal_session)
    monkeypatch.setattr(XPayClient, "close", _FakeXPayClient.close)


@pytest.mark.asyncio
async def test_portal_returns_url(fake_session, fake_polar):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)
    fake_session.added.append(
        Organization(
            id=org_id,
            name="T",
            slug="t",
            plan="starter",
            credits_monthly=5000,
            credits_used=0,
        )
    )

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _get(client, "/api/v1/billing/portal", token=token)

    assert response.status_code == 200, response.text
    data = response.json()
    assert "url" in data and data["url"], data
    assert "polar.sh/customer-portal" in data["url"], data


@pytest.mark.asyncio
async def test_portal_unauthenticated_401(fake_session):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/billing/portal")
    assert response.status_code == 401, response.text
