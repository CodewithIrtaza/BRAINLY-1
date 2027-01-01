"""Integration tests for auth register/login/verify (T02).

Covers the /auth contract:
- register a new owner -> 201 {user_id, message:"verify_email"} + org row
  (id=user_id, plan="free", credits_monthly=500)
- duplicate email -> 409
- login with wrong password -> 401
- email verification -> 200 {access_token, refresh_token}, user marked verified
- owner isolation: user B's org_id != user A's
- invalid email -> 422; short password -> 422

No real DATABASE_URL is needed: get_db is overridden with an in-memory
AsyncSession double. JWT secrets are patched with test-only dummy values.
"""

from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
from httpx import ASGITransport, AsyncClient
from jose import jwt

from app.api.v1.deps import get_db
from app.core.config import settings
from app.core.security import ALGORITHM
from app.main import app
from app.models.core import Base, Organization, User

EMAIL_VERIFICATION_EXPIRE_MINUTES = 60 * 24 * 7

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

    def add(self, obj):
        self.added.append(obj)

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


def _make_verification_token(user_id: UUID) -> str:
    expire = datetime.now(UTC) + timedelta(minutes=EMAIL_VERIFICATION_EXPIRE_MINUTES)
    return jwt.encode(
        {
            "sub": str(user_id),
            "org_id": str(user_id),
            "type": "email_verification",
            "exp": int(expire.timestamp()),
        },
        settings.get_required("JWT_SECRET"),
        algorithm=ALGORITHM,
    )


async def _post(client, path, payload):
    return await client.post(path, json=payload)


@pytest.mark.asyncio
async def test_register_creates_user_and_organization(fake_session):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client,
            "/auth/register",
            {"email": "new@brainly.local", "password": "Str0ng!"},
        )

    assert response.status_code == 201, response.text
    data = response.json()
    user_id = UUID(data["user_id"])
    assert data["message"] == "verify_email"

    orgs = [o for o in fake_session.added if isinstance(o, Organization) and o.id == user_id]
    assert len(orgs) == 1
    org = orgs[0]
    assert org.plan == "free"
    assert org.credits_monthly == 500


@pytest.mark.asyncio
async def test_register_duplicate_email_conflicts(fake_session):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        payload = {"email": "dup@brainly.local", "password": "Str0ng!"}
        await _post(client, "/auth/register", payload)
        response = await _post(client, "/auth/register", payload)

    assert response.status_code == 409, response.text


@pytest.mark.asyncio
async def test_login_wrong_password_401(fake_session):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        register_payload = {"email": "owner@brainly.local", "password": "Str0ng!"}
        await _post(client, "/auth/register", register_payload)
        login_payload = {"email": "owner@brainly.local", "password": "WrongPass!"}
        response = await _post(client, "/auth/login", login_payload)

    assert response.status_code == 401, response.text


@pytest.mark.asyncio
async def test_verify_activates_user_and_issues_tokens(fake_session):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        register_res = await _post(
            client, "/auth/register", {"email": "verify@brainly.local", "password": "Str0ng!"}
        )
        user_id = register_res.json()["user_id"]

        response = await _post(
            client, "/auth/verify", {"token": _make_verification_token(UUID(user_id))}
        )

    assert response.status_code == 200, response.text
    data = response.json()
    assert "access_token" in data and data["access_token"]
    assert "refresh_token" in data and data["refresh_token"]

    users = [o for o in fake_session.added if isinstance(o, User) and o.id == UUID(user_id)]
    assert len(users) == 1
    assert users[0].is_verified is True


@pytest.mark.asyncio
async def test_register_owner_isolation(fake_session):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        res_a = await _post(
            client, "/auth/register", {"email": "a@brainly.local", "password": "Str0ng!"}
        )
        res_b = await _post(
            client, "/auth/register", {"email": "b@brainly.local", "password": "Str0ng!"}
        )

    user_a = UUID(res_a.json()["user_id"])
    user_b = UUID(res_b.json()["user_id"])
    assert user_a != user_b
    org_b = [o for o in fake_session.added if isinstance(o, Organization) and o.id == user_b][0]
    assert org_b.id != user_a


@pytest.mark.asyncio
async def test_register_invalid_email_422(fake_session):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client, "/auth/register", {"email": "not-an-email", "password": "Str0ng!"}
        )
    assert response.status_code == 422, response.text


@pytest.mark.asyncio
async def test_register_short_password_422(fake_session):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client, "/auth/register", {"email": "ok@brainly.local", "password": "abc"}
        )
    assert response.status_code == 422, response.text
