"""Org request/response schemas (T17: PATCH writes an audit-log entry)."""

from uuid import UUID

from pydantic import BaseModel, Field


class OrganizationPatch(BaseModel):
    """Request to partially update an organization."""

    name: str | None = Field(default=None, min_length=1, max_length=255)
    slug: str | None = Field(default=None, min_length=1, max_length=255)
    branding: dict | None = None
    settings: dict | None = None


class OrganizationResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    branding: dict
    settings: dict
    plan: str
    credits_monthly: int
    credits_used: int
