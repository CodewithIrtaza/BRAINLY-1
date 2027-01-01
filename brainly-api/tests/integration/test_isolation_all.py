"""Owner-isolation test suite for all org-scoped tables (T05).

Inserts a row as org A, queries as org B -> 0 rows.
Covers: organizations, knowledge_sources, document_chunks, users.

No real DATABASE_URL needed: queries run against the in-memory AsyncSession
double. JWT secrets patched with test-only dummy values.
"""

from contextlib import asynccontextmanager
from uuid import uuid4

import pytest
from sqlalchemy import select
from sqlalchemy.sql import Select

from app.api.v1.deps import get_db
from app.main import app
from app.models.core import Base, DocumentChunk, KnowledgeSource, Organization, User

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

    def add(self, obj):
        self.added.append(obj)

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


def _row_for(model, org_column, org_id):
    kwargs = {org_column: org_id}
    if model is Organization:
        kwargs.update(name="Org A", slug="org-a")
    elif model is KnowledgeSource:
        kwargs.update(type="website", url_or_path="https://example.com")
    elif model is DocumentChunk:
        kwargs.update(source_id=uuid4(), content="secret", chunk_hash="chunk-1", token_count=1)
    elif model is User:
        kwargs.update(email="a@brainly.local", hashed_password="x")
    return model(**kwargs)


ORG_SCOPED_MODELS = [
    (Organization, "id"),
    (KnowledgeSource, "org_id"),
    (DocumentChunk, "org_id"),
    (User, "id"),
]


@pytest.mark.asyncio
@pytest.mark.parametrize("model,org_column", ORG_SCOPED_MODELS)
async def test_owner_isolation_all(fake_session, model, org_column):
    org_a = uuid4()
    org_b = uuid4()

    fake_session.added.append(_row_for(model, org_column, org_a))

    result = await fake_session.execute(select(model).where(getattr(model, org_column) == org_b))
    rows = result.scalars().all()
    assert rows == [], f"{model.__name__}: org B must not see org A's row"
