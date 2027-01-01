"""Unit tests for usage limits & quotas (T10).

Covers the BillingManager credit-deduction logic and the
``GET /api/v1/billing/usage`` contract shape:
- 1 message = 1 credit, 1 action = 5 credits, 1 WhatsApp = 2 credits
- warning state at >= 80% of the monthly limit
- QUOTA_EXCEEDED (409) once the limit is reached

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
from app.models.billing import UsageEvent
from app.models.core import Base, Organization
from app.services.billing.manager import BillingManager, QuotaExceeded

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


@pytest.mark.asyncio
async def test_message_deducts_one_credit(fake_session):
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
    manager = BillingManager(fake_session, org_id)
    state = await manager.record_usage("message")
    assert state["credits_used"] == 1
    assert state["credits_limit"] == 500
    assert state["remaining"] == 499


@pytest.mark.asyncio
async def test_action_deducts_five_credits(fake_session):
    org_id = uuid4()
    fake_session.added.append(
        Organization(
            id=org_id, name="T", slug="t", plan="free", credits_monthly=100, credits_used=0
        )
    )
    manager = BillingManager(fake_session, org_id)
    state = await manager.record_usage("action")
    assert state["credits_used"] == 5


@pytest.mark.asyncio
async def test_whatsapp_deducts_two_credits(fake_session):
    org_id = uuid4()
    fake_session.added.append(
        Organization(
            id=org_id, name="T", slug="t", plan="free", credits_monthly=100, credits_used=0
        )
    )
    manager = BillingManager(fake_session, org_id)
    state = await manager.record_usage("whatsapp")
    assert state["credits_used"] == 2


@pytest.mark.asyncio
async def test_warning_at_80_percent(fake_session):
    org_id = uuid4()
    fake_session.added.append(
        Organization(id=org_id, name="T", slug="t", plan="free", credits_monthly=10, credits_used=0)
    )
    manager = BillingManager(fake_session, org_id)
    for _ in range(8):  # 8 of 10 = 80% -> warning
        await manager.record_usage("message")
    state = await manager.quota_status()
    assert state["credits_used"] == 8
    assert state["warning"] is True
    assert state["at_limit"] is False


@pytest.mark.asyncio
async def test_quota_exceeded_at_limit(fake_session):
    org_id = uuid4()
    fake_session.added.append(
        Organization(id=org_id, name="T", slug="t", plan="free", credits_monthly=3, credits_used=0)
    )
    manager = BillingManager(fake_session, org_id)
    for _ in range(3):
        await manager.record_usage("message")  # reaches limit
    assert (await manager.quota_status())["at_limit"] is True
    with pytest.raises(QuotaExceeded) as exc:
        await manager.record_usage("message")  # 4th would exceed
    assert exc.value.status_code == 409
    assert exc.value.code == "QUOTA_EXCEEDED"


@pytest.mark.asyncio
async def test_unknown_event_type_raises(fake_session):
    org_id = uuid4()
    fake_session.added.append(
        Organization(
            id=org_id, name="T", slug="t", plan="free", credits_monthly=100, credits_used=0
        )
    )
    manager = BillingManager(fake_session, org_id)
    with pytest.raises(ValueError, match="Unknown billing event type"):
        manager.credit_cost("not_a_type")


@pytest.mark.asyncio
async def test_usage_event_recorded(fake_session):
    org_id = uuid4()
    fake_session.added.append(
        Organization(
            id=org_id, name="T", slug="t", plan="free", credits_monthly=100, credits_used=0
        )
    )
    manager = BillingManager(fake_session, org_id)
    await manager.record_usage("message", metadata={"source": "playground"})
    events = [o for o in fake_session.added if isinstance(o, UsageEvent)]
    assert len(events) == 1
    assert events[0].event_type == "message"
    assert events[0].credits == 1
    assert events[0].org_id == org_id


@pytest.mark.asyncio
async def test_usage_endpoint_shape(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)
    fake_session.added.append(
        Organization(
            id=org_id, name="T", slug="t", plan="starter",
            credits_monthly=5000, credits_used=120,
        )
    )

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get(
            "/api/v1/billing/usage", headers={"Authorization": f"Bearer {token}"}
        )

    assert response.status_code == 200, response.text
    data = response.json()
    assert data["plan"] == "starter"
    assert data["credits_used"] == 120
    assert data["credits_limit"] == 5000
    assert "warning" in data
    assert "at_limit" in data
    assert "remaining" in data
    assert isinstance(data["events"], list)
