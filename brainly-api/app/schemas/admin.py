"""Admin request/response schemas: audit logs, API keys, webhook endpoints (T17)."""

from uuid import UUID

from pydantic import BaseModel, Field, HttpUrl


class AuditLogResponse(BaseModel):
    """A single tamper-evident audit-log entry."""

    id: UUID
    org_id: UUID
    actor_user_id: UUID | None
    action: str
    before: dict | None
    after: dict | None
    ip_address: str | None
    created_at: str


class AuditLogsResponse(BaseModel):
    items: list[AuditLogResponse]
    total: int


class ApiKeyCreate(BaseModel):
    """Request to create an API key."""

    name: str = Field(min_length=1, max_length=255)
    scopes: list[str] = []


class ApiKeyResponse(BaseModel):
    """Creation response: plaintext key returned once."""

    key: str
    key_id: UUID


class ApiKeyListItem(BaseModel):
    """List item: plaintext is never re-exposed."""

    id: UUID
    name: str
    key_hash: str
    scopes: list[str]
    created_at: str


class ApiKeysResponse(BaseModel):
    items: list[ApiKeyListItem]
    total: int


class WebhookEndpointCreate(BaseModel):
    """Request to create a webhook endpoint."""

    url: HttpUrl
    events: list[str] = []
    secret: str | None = None


class WebhookEndpointResponse(BaseModel):
    id: UUID
    org_id: UUID
    url: str
    events: list[str]
    secret: str | None
    created_at: str


class WebhookEndpointsResponse(BaseModel):
    items: list[WebhookEndpointResponse]
    total: int
