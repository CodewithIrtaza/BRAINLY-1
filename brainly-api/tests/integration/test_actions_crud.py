"""Integration tests for actions CRUD + TXT source type (T16).

Covers:
- POST /api/v1/actions {type, config} -> 201 Action
- PATCH /api/v1/actions/{id} {config} -> config updated
- DELETE /api/v1/actions/{id} -> {message:"deleted"}
- sheets / airtable action types accepted
- owner isolation: org B cannot patch/delete org A's action -> 404
- invalid action type -> 422
- knowledge source type "txt" accepted -> 201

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
from app.models.actions import Action
from app.models.core import Base, KnowledgeSource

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

    async def delete(self, obj):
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


async def _delete(client, path, token=None):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return await client.delete(path, headers=headers)


async def _get(client, path, token=None):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return await client.get(path, headers=headers)


@pytest.mark.asyncio
async def test_create_action_returns_action(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client,
            "/api/v1/actions",
            {"type": "sheets", "config": {"spreadsheet_id": "abc"}},
            token=token,
        )

    assert response.status_code == 201, response.text
    data = response.json()
    action_id = UUID(data["id"])
    assert data["type"] == "sheets"
    assert data["config"] == {"spreadsheet_id": "abc"}
    assert data["enabled"] is True
    assert data["org_id"] == str(org_id)

    actions = [o for o in fake_session.added if isinstance(o, Action) and o.id == action_id]
    assert len(actions) == 1
    assert actions[0].org_id == org_id
    assert actions[0].config == {"spreadsheet_id": "abc"}
    assert actions[0].enabled is True


@pytest.mark.asyncio
async def test_create_action_airtable_type_accepted(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client,
            "/api/v1/actions",
            {"type": "airtable", "config": {"base_id": "app123", "table": "Leads"}},
            token=token,
        )

    assert response.status_code == 201, response.text
    data = response.json()
    assert data["type"] == "airtable"
    assert data["config"] == {"base_id": "app123", "table": "Leads"}


@pytest.mark.asyncio
async def test_patch_action_updates_config(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)
    action_id = uuid4()

    fake_session.added.append(
        Action(
            id=action_id,
            org_id=org_id,
            type="sheets",
            config={"spreadsheet_id": "old"},
            enabled=True,
            created_at=datetime.now(UTC),
        )
    )

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _patch(
            client,
            f"/api/v1/actions/{action_id}",
            {"config": {"spreadsheet_id": "new", "tab": "Sheet1"}},
            token=token,
        )

    assert response.status_code == 200, response.text
    data = response.json()
    assert data["config"] == {"spreadsheet_id": "new", "tab": "Sheet1"}
    assert data["enabled"] is True

    actions = [o for o in fake_session.added if isinstance(o, Action) and o.id == action_id]
    assert len(actions) == 1
    assert actions[0].config == {"spreadsheet_id": "new", "tab": "Sheet1"}


@pytest.mark.asyncio
async def test_delete_action_removes(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)
    action_id = uuid4()

    fake_session.added.append(
        Action(
            id=action_id,
            org_id=org_id,
            type="sheets",
            config={},
            enabled=True,
            created_at=datetime.now(UTC),
        )
    )

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _delete(client, f"/api/v1/actions/{action_id}", token=token)

    assert response.status_code == 200, response.text
    assert response.json() == {"message": "deleted"}

    actions = [o for o in fake_session.added if isinstance(o, Action)]
    assert actions == []
    assert len(fake_session.deleted) == 1


@pytest.mark.asyncio
async def test_action_owner_isolation(fake_session):
    org_a = uuid4()
    org_b = uuid4()
    user_a = uuid4()
    user_b = uuid4()
    token_a = _make_jwt(user_a, org_a)
    token_b = _make_jwt(user_b, org_b)
    action_id = uuid4()

    fake_session.added.append(
        Action(
            id=action_id,
            org_id=org_a,
            type="sheets",
            config={},
            enabled=True,
            created_at=datetime.now(UTC),
        )
    )

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        res_a = await _patch(
            client, f"/api/v1/actions/{action_id}", {"config": {"x": 1}}, token=token_a
        )
        res_b = await _patch(
            client, f"/api/v1/actions/{action_id}", {"config": {"x": 1}}, token=token_b
        )

    assert res_a.status_code == 200, res_a.text
    assert res_b.status_code == 404, res_b.text


@pytest.mark.asyncio
async def test_delete_action_not_found_404(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _delete(client, f"/api/v1/actions/{uuid4()}", token=token)

    assert response.status_code == 404, response.text


@pytest.mark.asyncio
async def test_invalid_action_type_422(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client, "/api/v1/actions", {"type": "not-a-type", "config": {}}, token=token
        )

    assert response.status_code == 422, response.text


@pytest.mark.asyncio
async def test_create_source_txt_type_accepted(fake_session):
    """T16: knowledge source type "txt" is accepted (no validation error)."""
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client,
            "/api/v1/knowledge/sources",
            {"type": "txt", "url": "https://example.com/notes.txt"},
            token=token,
        )

    assert response.status_code == 201, response.text
    data = response.json()
    assert data["status"] == "processing"

    sources = [o for o in fake_session.added if isinstance(o, KnowledgeSource) and o.type == "txt"]
    assert len(sources) == 1
    assert sources[0].org_id == org_id


@pytest.mark.asyncio
async def test_create_source_product_catalog_type_accepted(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client,
            "/api/v1/knowledge/sources",
            {"type": "product_catalog", "url": "https://example.com/catalog.csv"},
            token=token,
        )

    assert response.status_code == 201, response.text
    assert response.json()["status"] == "processing"

    sources = [
        o
        for o in fake_session.added
        if isinstance(o, KnowledgeSource) and o.type == "product_catalog"
    ]
    assert len(sources) == 1
    assert sources[0].org_id == org_id


@pytest.mark.asyncio
async def test_list_actions_empty_and_with_items(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Empty list first.
        response = await _get(client, "/api/v1/actions", token=token)
        assert response.status_code == 200, response.text
        assert response.json()["items"] == []
        assert response.json()["total"] == 0

        # Create an action, then list again.
        await _post(
            client,
            "/api/v1/actions",
            {"type": "sheets", "config": {"spreadsheet_id": "abc"}},
            token=token,
        )
        response = await _get(client, "/api/v1/actions", token=token)
        assert response.status_code == 200, response.text
        data = response.json()
        assert len(data["items"]) == 1
        assert data["total"] == 1
        assert data["items"][0]["type"] == "sheets"
        assert data["items"][0]["org_id"] == str(org_id)
