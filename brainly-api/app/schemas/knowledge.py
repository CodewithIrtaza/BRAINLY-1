"""Knowledge source request/response schemas (T03)."""

from enum import StrEnum
from uuid import UUID

from pydantic import BaseModel, Field, HttpUrl


class SourceType(StrEnum):
    """Allowed knowledge source types."""

    website = "website"
    pdf = "pdf"
    docx = "docx"
    csv = "csv"
    faq = "faq"
    sitemap = "sitemap"


class SourceCreate(BaseModel):
    type: SourceType
    url: HttpUrl


class SourceResponse(BaseModel):
    id: UUID
    status: str


class FAQCreate(BaseModel):
    """Request to approve/append an FAQ knowledge source."""

    question: str = Field(min_length=1, max_length=2000)
    answer: str = Field(min_length=1, max_length=5000)
    source_ids: list[UUID] = []


class FAQResponse(BaseModel):
    """Response confirming an FAQ source row was created."""

    id: UUID
    type: str = "faq"
