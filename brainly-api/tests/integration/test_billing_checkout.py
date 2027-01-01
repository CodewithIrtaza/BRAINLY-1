"""Integration tests for Polar billing checkout + webhook (T11).

Covers the /billing contract:
- POST /billing/checkout {provider,plan,success_url,cancel_url} -> 200 {url} (fake Polar)
- unknown provider -> 400; unknown plan -> 400
- Polar webhook subscription.created -> Subscription row + plan + 5000 credits granted

No real DATABASE_URL or Polar key needed: get_db / get_session_context are
overridden with an in-memory AsyncSession double; PolarClient is monkeypatched
with a fake; JWT secrets and webhook secret are patched with test-only values.
"""

import json
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from hmac import new as hmac_new
from uuid import UUID, uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from jose import jwt

from app.api.v1.deps import get_db
from app.core.config import settings
from app.core.security import ALGORITHM
from app.main import app
from app.models.billing import Subscription, UsageEvent
from app.models.core import Base, Organization
from app.services.billing.polar_client import PolarClient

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

    @asynccontextmanager
    async def _override_get_session_context():
        yield session

    import app.api.v1.routes.webhooks as webhooks_mod

    webhooks_mod.get_session_context = _override_get_session_context
    try:
        yield session
    finally:
        app.dependency_overrides.pop(get_db, None)
        webhooks_mod.get_session_context = __import__(
            "app.core.database", fromlist=["get_session_context"]
        ).get_session_context


@pytest.fixture(autouse=True)
def _secrets(monkeypatch):
    monkeypatch.setattr("app.core.config.settings.JWT_SECRET", "test-jwt-secret-do-not-use-in-prod")
    monkeypatch.setattr(
        "app.core.config.settings.JWT_REFRESH_SECRET",
        "test-refresh-secret-do-not-use-in-prod",
    )
    monkeypatch.setattr("app.core.config.settings.POLAR_ACCESS_TOKEN", "test-polar-token")
    monkeypatch.setattr(
        "app.core.config.settings.POLAR_WEBHOOK_SECRET", "test-webhook-secret"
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


async def _post(client, path, payload, token=None, headers=None):
    h = dict(headers or {})
    if token:
        h["Authorization"] = f"Bearer {token}"
    return await client.post(path, json=payload, headers=h)


class _FakePolarClient:
    async def create_checkout(self, plan, success_url, cancel_url, customer_email=None):
        return "https://polar.sh/checkout/fake-session"

    async def close(self):
        return None


@pytest.fixture
def fake_polar(monkeypatch):
    monkeypatch.setattr(PolarClient, "create_checkout", _FakePolarClient.create_checkout)
    monkeypatch.setattr(PolarClient, "close", _FakePolarClient.close)


@pytest.mark.asyncio
async def test_checkout_returns_url(fake_session, fake_polar):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client,
            "/api/v1/billing/checkout",
            {
                "provider": "polar",
                "plan": "starter",
                "success_url": "https://example.com/success",
                "cancel_url": "https://example.com/cancel",
            },
            token=token,
        )

    assert response.status_code == 200, response.text
    data = response.json()
    assert data["url"] == "https://polar.sh/checkout/fake-session"


@pytest.mark.asyncio
async def test_checkout_unknown_provider_400(fake_session, fake_polar):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client,
            "/api/v1/billing/checkout",
            {
                "provider": "stripe",
                "plan": "starter",
                "success_url": "https://example.com/success",
                "cancel_url": "https://example.com/cancel",
            },
            token=token,
        )

    assert response.status_code == 400, response.text


@pytest.mark.asyncio
async def test_checkout_unknown_plan_400(fake_session, fake_polar):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client,
            "/api/v1/billing/checkout",
            {
                "provider": "polar",
                "plan": "enterprise",
                "success_url": "https://example.com/success",
                "cancel_url": "https://example.com/cancel",
            },
            token=token,
        )

    assert response.status_code == 400, response.text


def _polar_webhook_signature(body: bytes, secret: str = "test-webhook-secret") -> str:
    return hmac_new(secret.encode(), body, sha256).hexdigest()


@pytest.mark.asyncio
async def test_polar_webhook_subscription_created_grants_credits(fake_session):
    org_id = uuid4()
    # Seed the org so the webhook can find it.
    fake_session.added.append(
        Organization(
            id=org_id,
            name="Test Org",
            slug="test-org",
            plan="free",
            credits_monthly=500,
            credits_used=0,
        )
    )

    subscription = {
        "id": "sub_123",
        "plan": "starter",
        "status": "active",
        "current_period_end": "2027-02-01T00:00:00Z",
        "metadata": {"org_id": str(org_id)},
    }
    event = {"id": "evt_1", "type": "subscription.created", "data": {"subscription": subscription}}
    body = json.dumps(event).encode()
    signature = _polar_webhook_signature(body)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/webhooks/polar",
            content=body,
            headers={
                "content-type": "application/json",
                "polar-webhook-signature": signature,
            },
        )

    assert response.status_code == 200, response.text
    assert response.json() == {"received": True}

    subs = [o for o in fake_session.added if isinstance(o, Subscription)]
    assert len(subs) == 1
    assert subs[0].provider_subscription_id == "sub_123"
    assert subs[0].plan == "starter"
    assert subs[0].credits_granted == 5000
    assert subs[0].org_id == org_id

    # 5000 credits granted as a topup usage event.
    topups = [
        o for o in fake_session.added if isinstance(o, UsageEvent) and o.event_type == "topup"
    ]
    assert len(topups) == 1
    assert topups[0].credits == 5000

    # Org plan and monthly credits updated.
    orgs = [o for o in fake_session.added if isinstance(o, Organization) and o.id == org_id]
    assert len(orgs) == 1
    assert orgs[0].plan == "starter"
    assert orgs[0].credits_monthly == 5000


@pytest.mark.asyncio
async def test_polar_webhook_bad_signature_401(fake_session):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/webhooks/polar",
            content=b'{"id":"evt_1","type":"subscription.created","data":{}}',
            headers={
                "content-type": "application/json",
                "polar-webhook-signature": "bad-signature",
            },
        )
    assert response.status_code == 401, response.text
