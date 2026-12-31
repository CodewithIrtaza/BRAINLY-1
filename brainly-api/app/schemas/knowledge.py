"""Knowledge source request/response schemas (T03)."""

from enum import StrEnum
from uuid import UUID

from pydantic import BaseModel, HttpUrl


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
