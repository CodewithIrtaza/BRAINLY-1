"""Playground ask request/response schemas (T03)."""

from uuid import UUID

from pydantic import BaseModel, Field

MAX_QUESTION_LENGTH = 2000


class Citation(BaseModel):
    """A source citation attached to a grounded answer."""

    source_id: UUID
    chunk_id: UUID | None = None
    preview: str
    score: float


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=MAX_QUESTION_LENGTH)
    language: str | None = None


class AskResponse(BaseModel):
    answer: str
    citations: list[Citation]
    confidence: float
