"""Row-Level Security middleware for multi-tenancy."""

from contextvars import ContextVar
from uuid import UUID
from fastapi import Request
from fastapi.security import HTTPAuthorizationCredentials
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

import jwt

from app.core.config import settings
from app.core.database import get_session_context
from app.core.security import get_current_org_id, verify_service_token, extract_widget_token


# Context variable to hold current org_id for the request
current_org_id: ContextVar[UUID | None] = ContextVar("current_org_id", default=None)


class RLSMiddleware(BaseHTTPMiddleware):
    """Middleware that sets the RLS context for each request.
    
    Sets `SET LOCAL app.current_org_id = '<org_id>'` on the database session
    so that RLS policies automatically filter rows by org_id.
    """
    
    async def dispatch(self, request: Request, call_next):
        # Skip RLS for health checks and public endpoints
        if request.url.path in ("/", "/healthz", "/docs", "/redoc", "/openapi.json"):
            return await call_next(request)
        
        org_id: UUID | None = None
        
        # Try to get org_id from different auth methods
        # 1. JWT access token (Dashboard API)
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header[7:]
            # Check if it's a service token (sub=worker)
            try:
                import jwt
                from app.core.config import settings
                payload = jwt.decode(
                    token, 
                    settings.get_required("JWT_SECRET"), 
                    algorithms=["HS256"],
                    options={"verify_exp": True}
                )
                if payload.get("sub") == "worker" and payload.get("type") == "service":
                    org_id = UUID(payload["org_id"])
            except Exception:
                pass
            
            # If not service token, try regular access token
            if org_id is None:
                try:
                    org_id = await get_current_org_id(HTTPAuthorizationCredentials(scheme="Bearer", credentials=token))
                except Exception:
                    pass
        
        # 2. Widget token (Widget API)
        if org_id is None:
            try:
                widget_token = extract_widget_token(request)
                # The actual org_id lookup happens in the widget route dependency
                # We'll set it via request.state for the route to populate
                request.state.widget_token = widget_token
            except Exception:
                pass
        
        # 3. Service token (Internal workers/pg_cron)
        if org_id is None and auth_header and auth_header.startswith("Bearer "):
            token = auth_header[7:]
            try:
                org_id = verify_service_token(token)
            except Exception:
                pass
        
        # Set the context variable
        token = current_org_id.set(org_id)
        request.state.org_id = org_id
        
        try:
            response = await call_next(request)
            return response
        finally:
            current_org_id.reset(token)


def get_current_org_id_from_context() -> UUID | None:
    """Get the current org_id from the request context."""
    return current_org_id.get()


async def set_rls_session(org_id: UUID | None):
    """Set the RLS session variable on the current database session.
    
    This should be called at the start of each database operation
    when using the session directly (not via FastAPI dependency).
    """
    if org_id is None:
        return
    
    async with get_session_context() as session:
        await session.execute(
            f"SET LOCAL app.current_org_id = '{org_id}'"
        )