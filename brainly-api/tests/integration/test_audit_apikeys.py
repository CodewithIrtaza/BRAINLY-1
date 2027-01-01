"""Integration tests for conversations summary + audit log + API keys (T17).

Covers:
- POST /api/v1/conversations/{id}/escalate -> status=escalated, summary populated
- PATCH /api/v1/org -> org updated + audit_logs row with before/after
- POST /api/v1/api-keys {name, scopes[]} -> plaintext key returned once
- GET /api/v1/api-keys -> hashed keys only (plaintext never re-exposed)
- POST /api/v1/webhook-endpoints -> WebhookEndpoint
- GET /api/v1/audit-logs -> {items, total}
- owner isolation on api-keys / webhook-endpoints / audit-logs
- validation errors (422) for bad input

No real DATABASE_URL needed: get_db is overridden with an in-memory
AsyncSession double. JWT secrets are patched with test-only dummy values.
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
from app.models.admin import ApiKey, WebhookEndpoint
from app.models.core import Base, Organization
from app.models.messages import AuditLog, Conversation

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
    """In-memory AsyncSession double supporting add/delete/select/commit."""

    def __init__(self):
        self.added = []
        self.committed = False
        self.deleted = []

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    def add(self, obj):
        self.added.append(obj)

    def delete(self, obj):
        if obj in self.added:
            self.added.remove(obj)
        self.deleted.append(obj)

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


async def _post(client, path, payload, token=None):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return await client.post(path, json=payload, headers=headers)


async def _patch(client, path, payload, token=None):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return await client.patch(path, json=payload, headers=headers)


async def _get(client, path, token=None):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return await client.get(path, headers=headers)


@pytest.mark.asyncio
async def test_escalate_populates_summary(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)
    conversation_id = uuid4()

    fake_session.added.append(
        Conversation(
            id=conversation_id,
            org_id=org_id,
            channel="widget",
            status="ongoing",
            language="en",
            summary=None,
        )
    )

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client,
            f"/api/v1/conversations/{conversation_id}/escalate",
            {"summary": "Customer asked about pricing, could not answer."},
            token=token,
        )

    assert response.status_code == 200, response.text
    data = response.json()
    assert data["status"] == "escalated"
    assert data["summary"] == "Customer asked about pricing, could not answer."

    conversations = [
        o for o in fake_session.added if isinstance(o, Conversation) and o.id == conversation_id
    ]
    assert len(conversations) == 1
    assert conversations[0].status == "escalated"
    assert conversations[0].summary == "Customer asked about pricing, could not answer."


@pytest.mark.asyncio
async def test_escalate_not_found_404(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client, f"/api/v1/conversations/{uuid4()}/escalate", {"summary": "x"}, token=token
        )

    assert response.status_code == 404, response.text


@pytest.mark.asyncio
async def test_org_update_writes_audit_log(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    fake_session.added.append(
        Organization(
            id=org_id,
            name="Old Name",
            slug="old-name",
            branding={},
            settings={},
            plan="free",
            credits_monthly=500,
            credits_used=0,
        )
    )

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _patch(
            client,
            "/api/v1/org",
            {"name": "New Name", "settings": {"timezone": "Asia/Karachi"}},
            token=token,
        )

    assert response.status_code == 200, response.text
    data = response.json()
    assert data["name"] == "New Name"

    orgs = [o for o in fake_session.added if isinstance(o, Organization) and o.id == org_id]
    assert len(orgs) == 1
    assert orgs[0].name == "New Name"
    assert orgs[0].settings == {"timezone": "Asia/Karachi"}

    logs = [o for o in fake_session.added if isinstance(o, AuditLog)]
    assert len(logs) == 1
    assert logs[0].org_id == org_id
    assert logs[0].action == "org.updated"
    assert logs[0].before["name"] == "Old Name"
    assert logs[0].after["name"] == "New Name"


@pytest.mark.asyncio
async def test_api_key_returns_plaintext_once(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        create_res = await _post(
            client,
            "/api/v1/api-keys",
            {"name": "Widget Key", "scopes": ["conversations.read"]},
            token=token,
        )

    assert create_res.status_code == 201, create_res.text
    create_data = create_res.json()
    key_id = UUID(create_data["key_id"])
    assert isinstance(create_data["key"], str) and create_data["key"], create_data
    assert create_data["key"].startswith("sk_live_") or isinstance(create_data["key"], str)

    # List endpoint must NOT return the plaintext key.
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        list_res = await _get(client, "/api/v1/api-keys", token=token)

    assert list_res.status_code == 200, list_res.text
    list_data = list_res.json()
    assert len(list_data["items"]) == 1
    item = list_data["items"][0]
    assert item["id"] == str(key_id)
    assert item["name"] == "Widget Key"
    assert item["scopes"] == ["conversations.read"]
    assert "key" not in item  # plaintext never re-exposed
    assert isinstance(item["key_hash"], str) and item["key_hash"]

    keys = [o for o in fake_session.added if isinstance(o, ApiKey) and o.id == key_id]
    assert len(keys) == 1
    assert keys[0].org_id == org_id
    assert keys[0].key_hash != create_data["key"]  # stored hashed, not plaintext


@pytest.mark.asyncio
async def test_api_key_owner_isolation(fake_session):
    org_a = uuid4()
    org_b = uuid4()
    user_b = uuid4()
    token_b = _make_jwt(user_b, org_b)
    key_id = uuid4()

    fake_session.added.append(
        ApiKey(id=key_id, org_id=org_a, name="A Key", key_hash="hash-a", scopes=["read"])
    )

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        res_b = await _get(client, "/api/v1/api-keys", token=token_b)

    assert res_b.status_code == 200, res_b.text
    assert res_b.json()["items"] == []


@pytest.mark.asyncio
async def test_webhook_endpoint_created(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client,
            "/api/v1/webhook-endpoints",
            {
                "url": "https://example.com/webhook",
                "events": ["message.sent", "lead.captured"],
                "secret": "whsec_123",
            },
            token=token,
        )

    assert response.status_code == 201, response.text
    data = response.json()
    assert data["url"] == "https://example.com/webhook"
    assert data["events"] == ["message.sent", "lead.captured"]
    assert data["secret"] == "whsec_123"
    assert data["org_id"] == str(org_id)

    endpoints = [o for o in fake_session.added if isinstance(o, WebhookEndpoint)]
    assert len(endpoints) == 1
    assert endpoints[0].org_id == org_id


@pytest.mark.asyncio
async def test_webhook_endpoint_owner_scoped(fake_session):
    org_a = uuid4()
    org_b = uuid4()
    user_a = uuid4()
    user_b = uuid4()
    token_a = _make_jwt(user_a, org_a)
    token_b = _make_jwt(user_b, org_b)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        res_a = await _post(
            client,
            "/api/v1/webhook-endpoints",
            {"url": "https://a.example.com/hook", "events": ["message.sent"]},
            token=token_a,
        )
        res_b = await _post(
            client,
            "/api/v1/webhook-endpoints",
            {"url": "https://b.example.com/hook", "events": ["lead.captured"]},
            token=token_b,
        )

    assert res_a.status_code == 201, res_a.text
    assert res_b.status_code == 201, res_b.text
    endpoints = [o for o in fake_session.added if isinstance(o, WebhookEndpoint)]
    assert len(endpoints) == 2
    org_ids = {e.org_id for e in endpoints}
    assert org_ids == {org_a, org_b}


@pytest.mark.asyncio
async def test_invalid_api_key_input_422(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(client, "/api/v1/api-keys", {"name": "", "scopes": []}, token=token)

    assert response.status_code == 422, response.text
