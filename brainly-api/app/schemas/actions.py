"""Action request/response schemas (T16)."""

from enum import StrEnum
from uuid import UUID

from pydantic import BaseModel, Field


class ActionType(StrEnum):
    """Allowed action types. sheets/airtable added in T16."""

    booking = "booking"
    order_lookup = "order_lookup"
    ticket = "ticket"
    payment = "payment"
    custom_api = "custom_api"
    sheets = "sheets"
    airtable = "airtable"


class ActionCreate(BaseModel):
    """Request to create an action."""

    type: ActionType
    config: dict = Field(default_factory=dict)
    enabled: bool = True


class ActionResponse(BaseModel):
    """Response describing a configured action."""

    id: UUID
    org_id: UUID
    type: str
    config: dict
    enabled: bool
    created_at: str


class ActionPatch(BaseModel):
    """Request to partially update an action."""

    config: dict | None = None
    enabled: bool | None = None
    type: ActionType | None = None
