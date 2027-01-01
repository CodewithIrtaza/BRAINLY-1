"""Integration tests for XPay PKR checkout + webhooks (T12).

Covers the /billing and /webhooks contracts:
- POST /billing/checkout {provider:"xpay",plan,success_url,cancel_url} -> 200 {url} (fake XPay)
- XPay webhook payment.success -> credits granted + Subscription active + plan activated
- XPay webhook payment.failed -> Subscription past_due

No real DATABASE_URL or XPay key needed: get_db / get_session_context are
overridden with an in-memory AsyncSession double; XPayClient is monkeypatched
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
from app.services.billing.xpay_client import XPayClient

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
    monkeypatch.setattr("app.core.config.settings.XPAY_API_KEY", "test-xpay-key")
    monkeypatch.setattr(
        "app.core.config.settings.XPAY_WEBHOOK_SECRET", "test-xpay-webhook-secret"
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


class _FakeXPayClient:
    async def create_checkout(self, plan, success_url, cancel_url, customer_email=None):
        return "https://xpay.postex.com/checkout/fake-session"

    async def close(self):
        return None


@pytest.fixture
def fake_xpay(monkeypatch):
    monkeypatch.setattr(XPayClient, "create_checkout", _FakeXPayClient.create_checkout)
    monkeypatch.setattr(XPayClient, "close", _FakeXPayClient.close)


@pytest.mark.asyncio
async def test_checkout_returns_url(fake_session, fake_xpay):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client,
            "/api/v1/billing/checkout",
            {
                "provider": "xpay",
                "plan": "starter",
                "success_url": "https://example.com/success",
                "cancel_url": "https://example.com/cancel",
            },
            token=token,
        )

    assert response.status_code == 200, response.text
    assert response.json()["url"] == "https://xpay.postex.com/checkout/fake-session"


def _xpay_webhook_signature(body: bytes, secret: str = "test-xpay-webhook-secret") -> str:
    return hmac_new(secret.encode(), body, sha256).hexdigest()


@pytest.mark.asyncio
async def test_xpay_webhook_payment_success_grants_credits(fake_session):
    org_id = uuid4()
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
        "id": "sub_456",
        "plan": "starter",
        "status": "active",
        "metadata": {"org_id": str(org_id)},
    }
    event = {"id": "evt_2", "type": "payment.success", "data": {"subscription": subscription}}
    body = json.dumps(event).encode()
    signature = _xpay_webhook_signature(body)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/webhooks/xpay",
            content=body,
            headers={
                "content-type": "application/json",
                "xpay-webhook-signature": signature,
            },
        )

    assert response.status_code == 200, response.text
    assert response.json() == {"received": True}

    subs = [o for o in fake_session.added if isinstance(o, Subscription)]
    assert len(subs) == 1
    assert subs[0].provider_subscription_id == "sub_456"
    assert subs[0].plan == "starter"
    assert subs[0].status == "active"
    assert subs[0].credits_granted == 5000
    assert subs[0].org_id == org_id

    topups = [
        o for o in fake_session.added if isinstance(o, UsageEvent) and o.event_type == "topup"
    ]
    assert len(topups) == 1
    assert topups[0].credits == 5000

    orgs = [o for o in fake_session.added if isinstance(o, Organization) and o.id == org_id]
    assert len(orgs) == 1
    assert orgs[0].plan == "starter"
    assert orgs[0].credits_monthly == 5000


@pytest.mark.asyncio
async def test_xpay_webhook_payment_failed_past_due(fake_session):
    org_id = uuid4()
    fake_session.added.append(
        Organization(
            id=org_id,
            name="Test Org",
            slug="test-org",
            plan="starter",
            credits_monthly=5000,
            credits_used=100,
        )
    )
    # Pre-existing active subscription from a prior payment.success.
    fake_session.added.append(
        Subscription(
            id=uuid4(),
            org_id=org_id,
            provider="xpay",
            provider_subscription_id="sub_456",
            plan="starter",
            status="active",
            credits_granted=5000,
        )
    )

    subscription = {
        "id": "sub_456",
        "plan": "starter",
        "metadata": {"org_id": str(org_id)},
    }
    event = {"id": "evt_3", "type": "payment.failed", "data": {"subscription": subscription}}
    body = json.dumps(event).encode()
    signature = _xpay_webhook_signature(body)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/webhooks/xpay",
            content=body,
            headers={
                "content-type": "application/json",
                "xpay-webhook-signature": signature,
            },
        )

    assert response.status_code == 200, response.text

    subs = [o for o in fake_session.added if isinstance(o, Subscription)]
    # The existing sub row is updated to past_due (idempotent by provider id).
    past_due = [s for s in subs if s.provider_subscription_id == "sub_456"]
    assert len(past_due) == 1
    assert past_due[0].status == "past_due"

    # No new credits granted on failure.
    topups = [
        o for o in fake_session.added if isinstance(o, UsageEvent) and o.event_type == "topup"
    ]
    assert len(topups) == 0

    # Monthly credit budget is not reset on a status-only failure.
    orgs = [o for o in fake_session.added if isinstance(o, Organization) and o.id == org_id]
    assert orgs[0].credits_monthly == 5000


@pytest.mark.asyncio
async def test_xpay_webhook_bad_signature_401(fake_session):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/webhooks/xpay",
            content=b'{"id":"evt_2","type":"payment.success","data":{}}',
            headers={
                "content-type": "application/json",
                "xpay-webhook-signature": "bad-signature",
            },
        )
    assert response.status_code == 401, response.text
