"""Integration tests for FAQ approve/append + answer flagging (T15).

Covers:
- POST /api/v1/faqs {question,answer,source_ids[]} -> 201 FAQ source row (type=faq)
- POST /api/v1/messages/{id}/flag -> message flagged=true + audit log entry
- owner isolation: org B cannot flag org A's message -> 404
- flag nonexistent message -> 404

No real DATABASE_URL needed: get_db is overridden with an in-memory
AsyncSession double; JWT secrets are patched with test-only values.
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
from app.models.core import Base, KnowledgeSource, Organization
from app.models.messages import AuditLog, Message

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


async def _post(client, path, payload, token=None):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return await client.post(path, json=payload, headers=headers)


@pytest.mark.asyncio
async def test_create_faq_creates_faq_source_row(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client,
            "/api/v1/knowledge/faqs",
            {
                "question": "What are the clinic hours?",
                "answer": "9am to 5pm, Monday to Friday.",
                "source_ids": [],
            },
            token=token,
        )

    assert response.status_code == 201, response.text
    data = response.json()
    faq_id = UUID(data["id"])
    assert data["type"] == "faq"

    faqs = [
        o
        for o in fake_session.added
        if isinstance(o, KnowledgeSource) and o.id == faq_id
    ]
    assert len(faqs) == 1
    assert faqs[0].type == "faq"
    assert faqs[0].org_id == org_id
    assert faqs[0].source_metadata["question"] == "What are the clinic hours?"
    assert faqs[0].source_metadata["answer"] == "9am to 5pm, Monday to Friday."


@pytest.mark.asyncio
async def test_create_faq_invalid_question_422(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client,
            "/api/v1/knowledge/faqs",
            {"question": "", "answer": "some answer", "source_ids": []},
            token=token,
        )

    assert response.status_code == 422, response.text


@pytest.mark.asyncio
async def test_flag_message_sets_flagged_plus_audit_log(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)
    message_id = uuid4()

    fake_session.added.append(
        Organization(
            id=org_id, name="T", slug="t", plan="free", credits_monthly=500, credits_used=0
        )
    )
    fake_session.added.append(
        Message(
            id=message_id,
            org_id=org_id,
            conversation_id=uuid4(),
            role="assistant",
            content="Clinic hours are 9am to 5pm.",
            flagged=False,
        )
    )

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client,
            f"/api/v1/conversations/messages/{message_id}/flag",
            {},
            token=token,
        )

    assert response.status_code == 200, response.text
    data = response.json()
    assert data["message_id"] == str(message_id)
    assert data["flagged"] is True

    msgs = [o for o in fake_session.added if isinstance(o, Message) and o.id == message_id]
    assert len(msgs) == 1
    assert msgs[0].flagged is True

    logs = [o for o in fake_session.added if isinstance(o, AuditLog)]
    assert len(logs) == 1
    assert logs[0].action == "message.flagged"
    assert logs[0].org_id == org_id


@pytest.mark.asyncio
async def test_flag_message_owner_isolation(fake_session):
    org_a = uuid4()
    org_b = uuid4()
    user_a = uuid4()
    user_b = uuid4()
    token_a = _make_jwt(user_a, org_a)
    token_b = _make_jwt(user_b, org_b)
    message_id = uuid4()

    fake_session.added.append(
        Organization(id=org_a, name="A", slug="a", plan="free", credits_monthly=500, credits_used=0)
    )
    fake_session.added.append(
        Organization(id=org_b, name="B", slug="b", plan="free", credits_monthly=500, credits_used=0)
    )
    fake_session.added.append(
        Message(
            id=message_id,
            org_id=org_a,
            conversation_id=uuid4(),
            role="assistant",
            content="Clinic hours are 9am to 5pm.",
            flagged=False,
        )
    )

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # org A can flag its own message.
        res_a = await _post(
            client,
            f"/api/v1/conversations/messages/{message_id}/flag",
            {},
            token=token_a,
        )
        # org B cannot flag org A's message.
        res_b = await _post(
            client,
            f"/api/v1/conversations/messages/{message_id}/flag",
            {},
            token=token_b,
        )

    assert res_a.status_code == 200, res_a.text
    assert res_b.status_code == 404, res_b.text

    msgs = [o for o in fake_session.added if isinstance(o, Message) and o.id == message_id]
    assert msgs[0].flagged is True


@pytest.mark.asyncio
async def test_flag_nonexistent_message_404(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client, f"/api/v1/conversations/messages/{uuid4()}/flag", {}, token=token
        )

    assert response.status_code == 404, response.text
