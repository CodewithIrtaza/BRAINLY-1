"""FastAPI dependencies."""

from uuid import UUID

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.security import (
    extract_widget_token,
    get_current_org_id,
    get_current_user_id,
    verify_service_token,
)

bearer_scheme = HTTPBearer(auto_error=False)


async def get_db(request: Request) -> AsyncSession:
    """Database session dependency.

    Binds `SET LOCAL app.current_org_id = '<org_id>'` on the session so RLS
    policies filter rows by the caller's org. `request.state.org_id` is set by
    `app.core.rls.RLSMiddleware` from the JWT/widget token on every request.
    """
    async for session in get_session():
        org_id = getattr(request.state, "org_id", None)
        if org_id is not None:
            async with session.begin():
                await session.execute(
                    text("SET LOCAL app.current_org_id = :org_id"),
                    {"org_id": str(org_id)},
                )
                yield session
        else:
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

    Placeholder - actual implementation will look up the token_hash
    in the widget_tokens table to find the org_id.
    """
    extract_widget_token(request)
    # TODO: Look up widget_token in database to get org_id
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
