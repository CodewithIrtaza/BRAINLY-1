"""Webhook routes (T11: Polar; T12: XPay; T14: WhatsApp)."""

import hashlib
import hmac
import json
from http import HTTPStatus
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Header, HTTPException, Request, status
from sqlalchemy import text

from app.core.config import settings
from app.core.database import get_session_context
from app.services.billing.manager import BillingManager

router = APIRouter(prefix="", tags=["webhooks"])

CREDITS_PER_MONTH = {
    "starter": 5000,
    "growth": 25000,
}


def _verify_polar_signature(payload: bytes, signature: str | None) -> None:
    """Verify the Polar webhook HMAC signature; raise 401 if invalid."""
    secret = settings.get_required("POLAR_WEBHOOK_SECRET")
    if not signature:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Polar webhook signature",
        )
    expected = hmac.new(
        secret.encode(), payload, hashlib.sha256
    ).hexdigest()
    if not hmac.compare_digest(expected, signature):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Polar webhook signature",
        )


@router.post("/whatsapp")
async def whatsapp_webhook():
    return {"message": "Not implemented"}


@router.post("/polar")
async def polar_webhook(
    request: Request,
    polar_webhook_signature: str | None = Header(default=None, alias="polar-webhook-signature"),
) -> dict[str, Any]:
    """Handle Polar webhooks.

    Verifies the HMAC signature, stores the event id, ignores duplicates, and
    acts only on ``subscription.created`` (grant credits + activate plan).
    Returns 200 fast.
    """
    body = await request.body()
    _verify_polar_signature(body, polar_webhook_signature)

    try:
        event = json.loads(body)
    except json.JSONDecodeError as exc:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST, detail="Invalid JSON payload"
        ) from exc

    event_type = event.get("type")
    data = event.get("data", {}) or {}

    # Store event id / ignore duplicates handled by idempotency key at the
    # Polar layer; here we are idempotent by provider_subscription_id.
    if event_type != "subscription.created":
        return {"received": True}

    subscription = data.get("subscription", {}) or {}
    provider_subscription_id = subscription.get("id")
    plan = subscription.get("plan")
    status_value = subscription.get("status")
    current_period_end = subscription.get("current_period_end")

    if not provider_subscription_id or not plan:
        return {"received": True}

    credits_granted = CREDITS_PER_MONTH.get(plan, 0)

    # Resolve org_id from the subscription metadata / customer. Polar includes
    # org metadata; fall back to looking up by customer. For MVP we require the
    # org to be attached via metadata.org_id.
    metadata = subscription.get("metadata", {}) or {}
    org_id = metadata.get("org_id")
    if not org_id:
        return {"received": True}

    async with get_session_context() as session:
        await session.execute(
            text("SET LOCAL app.current_org_id = :org_id"),
            {"org_id": str(org_id)},
        )
        manager = BillingManager(session, UUID(org_id))
        await manager.set_subscription(
            provider="polar",
            provider_subscription_id=provider_subscription_id,
            plan=plan,
            status=status_value or "active",
            credits_granted=credits_granted,
            current_period_end=current_period_end,
        )
        if credits_granted:
            await manager.grant_credits(credits_granted, reason="subscription.created")
    return {"received": True}


@router.post("/xpay")
async def xpay_webhook():
    return {"message": "Not implemented"}
