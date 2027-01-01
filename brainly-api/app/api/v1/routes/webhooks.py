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


def _verify_webhook_signature(payload: bytes, signature: str | None, secret_name: str) -> None:
    """Verify a provider webhook HMAC signature; raise 401 if invalid."""
    secret = settings.get_required(secret_name)
    if not signature:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Missing {secret_name}",
        )
    expected = hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, signature):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid {secret_name}",
        )


async def _apply_subscription_event(
    session,
    org_id: UUID,
    provider: str,
    subscription: dict[str, Any],
    event_id: str | None = None,
) -> None:
    """Apply a subscription webhook event: upsert row + grant credits.

    Idempotent by provider_subscription_id. Billing state comes only from the
    verified webhook, never from the client.
    """
    provider_subscription_id = subscription.get("id")
    plan = subscription.get("plan")
    status_value = subscription.get("status")
    current_period_end = subscription.get("current_period_end")

    if not provider_subscription_id or not plan:
        return

    credits_granted = CREDITS_PER_MONTH.get(plan, 0)
    manager = BillingManager(session, org_id)
    await manager.set_subscription(
        provider=provider,
        provider_subscription_id=provider_subscription_id,
        plan=plan,
        status=status_value or "active",
        credits_granted=credits_granted,
        current_period_end=current_period_end,
        event_id=event_id,
    )


def _org_id_from_subscription(subscription: dict[str, Any]) -> UUID | None:
    """Resolve org_id from subscription metadata."""
    metadata = subscription.get("metadata", {}) or {}
    org_id = metadata.get("org_id")
    if not org_id:
        return None
    try:
        return UUID(org_id)
    except (ValueError, AttributeError):
        return None


@router.post("/whatsapp")
async def whatsapp_webhook():
    return {"message": "Not implemented"}


@router.post("/polar")
async def polar_webhook(
    request: Request,
    polar_webhook_signature: str | None = Header(default=None, alias="polar-webhook-signature"),
) -> dict[str, Any]:
    """Handle Polar webhooks.

    Verifies the HMAC signature, is idempotent by subscription id, and acts
    only on ``subscription.created`` (grant credits + activate plan).
    Returns 200 fast.
    """
    body = await request.body()
    _verify_webhook_signature(body, polar_webhook_signature, "POLAR_WEBHOOK_SECRET")

    try:
        event = json.loads(body)
    except json.JSONDecodeError as exc:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST, detail="Invalid JSON payload"
        ) from exc

    if event.get("type") != "subscription.created":
        return {"received": True}

    subscription = event.get("data", {}).get("subscription", {}) or {}
    org_id = _org_id_from_subscription(subscription)
    if not org_id:
        return {"received": True}

    async with get_session_context() as session:
        await session.execute(
            text("SET LOCAL app.current_org_id = :org_id"),
            {"org_id": str(org_id)},
        )
        await _apply_subscription_event(
            session, org_id, "polar", subscription, event_id=event.get("id")
        )
    return {"received": True}


@router.post("/xpay")
async def xpay_webhook(
    request: Request,
    xpay_webhook_signature: str | None = Header(default=None, alias="xpay-webhook-signature"),
) -> dict[str, Any]:
    """Handle XPay webhooks.

    Verifies the HMAC signature. ``payment.success`` activates the subscription
    and grants credits; ``payment.failed`` marks the subscription ``past_due``
    and schedules a retry. Returns 200 fast.
    """
    body = await request.body()
    _verify_webhook_signature(body, xpay_webhook_signature, "XPAY_WEBHOOK_SECRET")

    try:
        event = json.loads(body)
    except json.JSONDecodeError as exc:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST, detail="Invalid JSON payload"
        ) from exc

    event_type = event.get("type")
    subscription = event.get("data", {}).get("subscription", {}) or {}
    org_id = _org_id_from_subscription(subscription)
    if not org_id:
        return {"received": True}

    async with get_session_context() as session:
        await session.execute(
            text("SET LOCAL app.current_org_id = :org_id"),
            {"org_id": str(org_id)},
        )
        manager = BillingManager(session, org_id)
        if event_type == "payment.success":
            await _apply_subscription_event(
                session, org_id, "xpay", subscription, event_id=event.get("id")
            )
        elif event_type == "payment.failed":
            await manager.set_subscription(
                provider="xpay",
                provider_subscription_id=subscription.get("id", ""),
                plan=subscription.get("plan", "starter"),
                status="past_due",
                credits_granted=0,
            )
            # Retry is scheduled by the billing worker (outside this slice);
            # record the failure so it can be retried.
    return {"received": True}
