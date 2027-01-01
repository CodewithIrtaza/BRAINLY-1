"""WhatsApp connect + channel status endpoints (T14).

- POST /api/v1/whatsapp/connect -> Meta OAuth URL (public, org-scoped via JWT)
- GET  /api/v1/whatsapp/channels -> connected channel row for the caller's org
"""

from __future__ import annotations

from urllib.parse import urlencode
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_db, get_org_id
from app.core.config import settings
from app.models.whatsapp import WhatsAppChannel

router = APIRouter(prefix="", tags=["whatsapp"])

WHATSAPP_OAUTH_BASE = "https://www.facebook.com/v20.0/dialog/oauth"
WHATSAPP_OAUTH_SCOPES = "whatsapp_business_messaging,whatsapp_business_management"


@router.post("/connect")
async def whatsapp_connect(
    db: AsyncSession = Depends(get_db),
    org_id: UUID = Depends(get_org_id),
) -> dict[str, str]:
    """Return the Meta OAuth URL to connect a WhatsApp Business number.

    The ``state`` param binds the OAuth flow to the caller's org so the
    callback can attribute the connected channel to the right org.
    """
    app_id = settings.get_required("WHATSAPP_APP_ID")
    redirect_uri = f"{settings.APP_BASE_URL.rstrip('/')}/api/v1/whatsapp/callback"
    state = str(org_id)
    params = {
        "client_id": app_id,
        "redirect_uri": redirect_uri,
        "scope": WHATSAPP_OAUTH_SCOPES,
        "state": state,
        "response_type": "code",
    }
    oauth_url = f"{WHATSAPP_OAUTH_BASE}?{urlencode(params)}"
    return {"oauth_url": oauth_url}


@router.get("/channels")
async def whatsapp_channels(
    db: AsyncSession = Depends(get_db),
    org_id: UUID = Depends(get_org_id),
) -> dict[str, list[dict[str, str | bool]]]:
    """Return the caller's connected WhatsApp channel(s)."""
    result = await db.execute(
        select(WhatsAppChannel).where(WhatsAppChannel.org_id == org_id)
    )
    channels = result.scalars().all()
    return {
        "channels": [
            {
                "phone_number_id": c.phone_number_id,
                "waba_id": c.waba_id,
                "connected": c.access_token_encrypted is not None
                and len(c.access_token_encrypted) > 0,
                "connected_at": c.connected_at.isoformat() if c.connected_at else "",
            }
            for c in channels
        ]
    }
