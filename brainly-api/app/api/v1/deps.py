"""FastAPI dependencies."""

from uuid import UUID
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_session
from app.core.rls import get_current_org_id_from_context
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    extract_widget_token,
    get_current_org_id,
    get_current_user_id,
    verify_service_token,
    verify_widget_token,
)

bearer_scheme = HTTPBearer(auto_error=False)


async def get_db() -> AsyncSession:
    """Database session dependency."""
    async for session in get_session():
        yield session


async def get_org_id(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> UUID:
    """Get org_id from access token."""
    return await get_current_org_id(credentials)


async def get_user_id(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> UUID:
    """Get user_id from access token."""
    return await get_current_user_id(credentials)


async def get_widget_org_id(request: Request) -> UUID:
    """Get org_id from widget_token.
    
    This is a placeholder - actual implementation will look up the token_hash
    in the widget_tokens table to find the org_id.
    """
    widget_token = extract_widget_token(request)
    # TODO: Look up widget_token in database to get org_id
    # For now, raise not implemented
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Widget token lookup not implemented",
    )


async def get_service_org_id(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> UUID:
    """Get org_id from service token (pg_cron jobs)."""
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Service token required",
        )
    return verify_service_token(credentials.credentials)