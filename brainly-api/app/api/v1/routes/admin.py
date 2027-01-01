"""Admin routes (T17): audit logs, API keys, webhook endpoints for the caller's org."""

import hashlib
import secrets
from datetime import UTC, datetime
from http import HTTPStatus
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_db, get_org_id
from app.models.admin import ApiKey, WebhookEndpoint
from app.models.messages import AuditLog
from app.schemas.admin import (
    ApiKeyCreate,
    ApiKeyListItem,
    ApiKeyResponse,
    ApiKeysResponse,
    AuditLogResponse,
    AuditLogsResponse,
    WebhookEndpointCreate,
    WebhookEndpointResponse,
)

API_KEY_PREFIX = "sk_live_"


def _hash_api_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


router = APIRouter(prefix="", tags=["admin"])


@router.get("/audit-logs", response_model=AuditLogsResponse)
async def get_audit_logs(
    db: AsyncSession = Depends(get_db),
    org_id: UUID = Depends(get_org_id),
    limit: int = 50,
    offset: int = 0,
) -> AuditLogsResponse:
    """List audit-log entries for the caller's org."""
    result = await db.execute(
        select(AuditLog)
        .where(AuditLog.org_id == org_id)
        .order_by(AuditLog.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    logs = result.scalars().all()
    return AuditLogsResponse(
        items=[
            AuditLogResponse(
                id=log.id,
                org_id=log.org_id,
                actor_user_id=log.actor_user_id,
                action=log.action,
                before=log.before,
                after=log.after,
                ip_address=log.ip_address,
                created_at=log.created_at.isoformat(),
            )
            for log in logs
        ],
        total=len(logs),
    )


@router.post("/api-keys", status_code=HTTPStatus.CREATED, response_model=ApiKeyResponse)
async def create_api_key(
    payload: ApiKeyCreate,
    db: AsyncSession = Depends(get_db),
    org_id: UUID = Depends(get_org_id),
) -> ApiKeyResponse:
    """Create an API key. The plaintext key is returned once and never again."""
    raw = secrets.token_urlsafe(32)
    key = f"{API_KEY_PREFIX}{raw}"
    key_hash = _hash_api_key(key)

    api_key = ApiKey(
        id=uuid4(),
        org_id=org_id,
        name=payload.name,
        key_hash=key_hash,
        scopes=payload.scopes,
        created_at=datetime.now(UTC),
    )
    db.add(api_key)
    await db.commit()
    return ApiKeyResponse(key=key, key_id=api_key.id)


@router.get("/api-keys", response_model=ApiKeysResponse)
async def list_api_keys(
    db: AsyncSession = Depends(get_db),
    org_id: UUID = Depends(get_org_id),
    limit: int = 50,
    offset: int = 0,
) -> ApiKeysResponse:
    """List the caller's org API keys (plaintext never re-exposed)."""
    result = await db.execute(
        select(ApiKey)
        .where(ApiKey.org_id == org_id)
        .order_by(ApiKey.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    keys = result.scalars().all()
    return ApiKeysResponse(
        items=[
            ApiKeyListItem(
                id=k.id,
                name=k.name,
                key_hash=k.key_hash,
                scopes=k.scopes,
                created_at=k.created_at.isoformat(),
            )
            for k in keys
        ],
        total=len(keys),
    )


@router.post(
    "/webhook-endpoints",
    status_code=HTTPStatus.CREATED,
    response_model=WebhookEndpointResponse,
)
async def create_webhook_endpoint(
    payload: WebhookEndpointCreate,
    db: AsyncSession = Depends(get_db),
    org_id: UUID = Depends(get_org_id),
) -> WebhookEndpointResponse:
    """Create a webhook endpoint for the caller's org."""
    endpoint = WebhookEndpoint(
        id=uuid4(),
        org_id=org_id,
        url=str(payload.url),
        events=payload.events,
        secret=payload.secret,
        created_at=datetime.now(UTC),
    )
    db.add(endpoint)
    await db.commit()
    return WebhookEndpointResponse(
        id=endpoint.id,
        org_id=endpoint.org_id,
        url=endpoint.url,
        events=endpoint.events,
        secret=endpoint.secret,
        created_at=endpoint.created_at.isoformat(),
    )
