"""Integration tests for WhatsApp connect + channel status (T14).

Covers:
- POST /api/v1/whatsapp/connect -> 200 {oauth_url} (Meta OAuth URL)
- GET /api/v1/whatsapp/channels -> connected channel with phone_number_id

No real DATABASE_URL or WhatsApp key needed: get_db is overridden with an
in-memory AsyncSession double; settings are patched with test-only values.
"""

from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from jose import jwt

from app.api.v1.deps import get_db
from app.core.config import settings
from app.core.security import ALGORITHM
from app.main import app
from app.models.core import Base
from app.models.whatsapp import WhatsAppChannel

TABLE_TO_MODEL = {mapper.local_table: mapper.class_ for mapper in Base.registry.mappers}


def _model_from_select(statement):
    from sqlalchemy.sql import Select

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
    monkeypatch.setattr("app.core.config.settings.WHATSAPP_APP_ID", "test-app-id")
    monkeypatch.setattr(
        "app.core.config.settings.APP_BASE_URL", "https://api.example.com"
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


async def _get(client, path, token=None):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return await client.get(path, headers=headers)


@pytest.mark.asyncio
async def test_whatsapp_connect_returns_oauth_url(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/whatsapp/connect", headers={"Authorization": f"Bearer {token}"}
        )

    assert response.status_code == 200, response.text
    data = response.json()
    assert "oauth_url" in data and data["oauth_url"]
    assert "test-app-id" in data["oauth_url"]
    assert str(org_id) in data["oauth_url"]
    assert "whatsapp_business_messaging" in data["oauth_url"]


@pytest.mark.asyncio
async def test_whatsapp_channels_returns_connected_channel(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    fake_session.added.append(
        WhatsAppChannel(
            id=uuid4(),
            org_id=org_id,
            phone_number_id="1234567890",
            waba_id="waba_123",
            access_token_encrypted="encrypted-token",
            connected_at=datetime.now(UTC),
        )
    )
    fake_session.added.append(
        WhatsAppChannel(
            id=uuid4(),
            org_id=uuid4(),
            phone_number_id="0987654321",
            waba_id="waba_b",
            access_token_encrypted="encrypted-token-b",
        )
    )

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _get(
            client, "/api/v1/whatsapp/channels", token=token
        )

    assert response.status_code == 200, response.text
    data = response.json()
    channels = data["channels"]
    assert len(channels) == 1
    assert channels[0]["phone_number_id"] == "1234567890"
    assert channels[0]["connected"] is True
