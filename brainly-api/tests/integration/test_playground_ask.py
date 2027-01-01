"""Integration tests for knowledge sources + playground ask (T03).

Covers the /knowledge/sources and /playground/ask contract:
- POST /knowledge/sources {type, url} -> 201 {id, status:"processing"}
- POST /playground/ask {question, language?} -> 200 {answer, citations[], confidence}
- empty / missing question -> 422
- invalid source type or url -> 422
- owner isolation: org A's source not returned under org B's JWT

No real DATABASE_URL is needed: get_db is overridden with an in-memory
AsyncSession double. JWT secrets are patched with test-only dummy values.
"""

from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from enum import StrEnum
from uuid import UUID, uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from jose import jwt
from sqlalchemy.sql import Select

from app.api.v1.deps import get_db
from app.core.config import settings
from app.core.security import ALGORITHM
from app.main import app
from app.models.core import Base, DocumentChunk, KnowledgeSource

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


async def _post(client, path, payload, token=None):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return await client.post(path, json=payload, headers=headers)


class SourceType(StrEnum):
    website = "website"
    pdf = "pdf"
    docx = "docx"
    csv = "csv"
    faq = "faq"
    sitemap = "sitemap"


@pytest.mark.asyncio
async def test_sources_requires_auth(fake_session):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client,
            "/api/v1/knowledge/sources",
            {"type": "website", "url": "https://example.com"},
        )

    assert response.status_code == 401, response.text


@pytest.mark.asyncio
async def test_ask_requires_auth(fake_session):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(client, "/api/v1/playground/ask", {"question": "hi"})

    assert response.status_code == 401, response.text


@pytest.mark.asyncio
async def test_create_source_returns_id_and_processing(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client,
            "/api/v1/knowledge/sources",
            {"type": "website", "url": "https://example.com"},
            token=token,
        )

    assert response.status_code == 201, response.text
    data = response.json()
    source_id = UUID(data["id"])
    assert data["status"] == "processing"

    sources = [
        o for o in fake_session.added if isinstance(o, KnowledgeSource) and o.id == source_id
    ]
    assert len(sources) == 1
    assert sources[0].org_id == org_id
    assert sources[0].type == "website"
    assert sources[0].url_or_path == "https://example.com/"


@pytest.mark.asyncio
async def test_create_source_invalid_type_422(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client,
            "/api/v1/knowledge/sources",
            {"type": "not-a-type", "url": "https://example.com"},
            token=token,
        )

    assert response.status_code == 422, response.text


@pytest.mark.asyncio
async def test_create_source_invalid_url_422(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client,
            "/api/v1/knowledge/sources",
            {"type": "website", "url": "not-a-url"},
            token=token,
        )

    assert response.status_code == 422, response.text


@pytest.mark.asyncio
async def test_ask_returns_answer_citations_confidence(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    # Seed a document chunk for org A.
    chunk_id = uuid4()
    source_id = uuid4()
    fake_session.added.append(
        DocumentChunk(
            id=chunk_id,
            org_id=org_id,
            source_id=source_id,
            content="Clinic hours are 9am to 5pm, Monday to Friday.",
            chunk_hash="chunk-abc",
            token_count=10,
        )
    )

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(
            client,
            "/api/v1/playground/ask",
            {"question": "What are the clinic hours?"},
            token=token,
        )

    assert response.status_code == 200, response.text
    data = response.json()
    assert isinstance(data["answer"], str) and data["answer"], data
    assert isinstance(data["citations"], list) and len(data["citations"]) >= 1, data
    citation = data["citations"][0]
    assert "source_id" in citation and "preview" in citation
    assert isinstance(data["confidence"], int | float)
    assert 0 <= data["confidence"] <= 1


@pytest.mark.asyncio
async def test_ask_empty_question_422(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(client, "/api/v1/playground/ask", {"question": ""}, token=token)

    assert response.status_code == 422, response.text


@pytest.mark.asyncio
async def test_ask_missing_question_422(fake_session):
    org_id = uuid4()
    user_id = uuid4()
    token = _make_jwt(user_id, org_id)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await _post(client, "/api/v1/playground/ask", {}, token=token)

    assert response.status_code == 422, response.text


@pytest.mark.asyncio
async def test_ask_owner_isolation(fake_session):
    org_a = uuid4()
    org_b = uuid4()
    user_a = uuid4()
    user_b = uuid4()
    token_a = _make_jwt(user_a, org_a)
    token_b = _make_jwt(user_b, org_b)

    # org A owns a chunk; org B has none.
    fake_session.added.append(
        DocumentChunk(
            id=uuid4(),
            org_id=org_a,
            source_id=uuid4(),
            content="Clinic hours are 9am to 5pm.",
            chunk_hash="chunk-a",
            token_count=5,
        )
    )

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        res_a = await _post(
            client,
            "/api/v1/playground/ask",
            {"question": "clinic hours"},
            token=token_a,
        )
        res_b = await _post(
            client,
            "/api/v1/playground/ask",
            {"question": "clinic hours"},
            token=token_b,
        )

    assert res_a.status_code == 200, res_a.text
    assert res_b.status_code == 200, res_b.text
    data_a = res_a.json()
    data_b = res_b.json()
    # org A finds its chunk; org B finds nothing (falls back to "I don't know").
    assert data_a["citations"] and data_a["citations"][0]["preview"], data_a
    assert not data_b["citations"], data_b
    assert "I don't know" in data_b["answer"], data_b
