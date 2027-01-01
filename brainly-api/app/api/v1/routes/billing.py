"""Billing routes (T10: usage; T11: Polar checkout; T12: XPay checkout; portal in T13)."""

from http import HTTPStatus
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, HttpUrl
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_db, get_org_id
from app.core.config import settings
from app.services.billing.manager import BillingManager
from app.services.billing.polar_client import PolarClient, PolarClientError
from app.services.billing.xpay_client import XPayClient, XPayClientError

SUPPORTED_PROVIDERS = ("polar", "xpay")
SUPPORTED_PLANS = ("starter", "growth")


def _billing_client(provider: str):
    """Return the billing provider client for ``provider``."""
    if provider == "polar":
        return PolarClient(access_token=settings.get_required("POLAR_ACCESS_TOKEN"))
    if provider == "xpay":
        return XPayClient(api_key=settings.get_required("XPAY_API_KEY"))
    raise HTTPException(
        status_code=HTTPStatus.BAD_REQUEST,
        detail=f"Provider {provider!r} not implemented",
    )


router = APIRouter(prefix="", tags=["billing"])


class CheckoutRequest(BaseModel):
    """Request to start a checkout session for a paid plan."""

    provider: str = Field(min_length=1, max_length=32)
    plan: str = Field(min_length=1, max_length=32)
    success_url: HttpUrl
    cancel_url: HttpUrl


class CheckoutResponse(BaseModel):
    url: str


class PortalResponse(BaseModel):
    url: str


@router.get("/portal", response_model=PortalResponse)
async def get_portal(
    org_id: UUID = Depends(get_org_id),
) -> PortalResponse:
    """Open a customer-portal session for the caller's org.

    Opens the provider's billing portal (default: Polar) so the owner can
    manage their subscription and payment methods. Returns the portal URL.
    """
    client = _billing_client("polar")
    try:
        url = await client.create_portal_session(
            customer_id=str(org_id),
            return_url=str(settings.APP_BASE_URL),
        )
    except (PolarClientError, XPayClientError) as exc:
        raise HTTPException(
            status_code=HTTPStatus.BAD_GATEWAY, detail=str(exc)
        ) from exc
    finally:
        await client.close()
    return PortalResponse(url=url)


@router.post("/checkout", response_model=CheckoutResponse)
async def create_checkout(
    payload: CheckoutRequest,
    db: AsyncSession = Depends(get_db),
    org_id: UUID = Depends(get_org_id),
) -> CheckoutResponse:
    """Start a checkout session and return the provider's hosted checkout URL."""
    if payload.plan not in SUPPORTED_PLANS:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail=f"Plan {payload.plan!r} not available for checkout",
        )

    client = _billing_client(payload.provider)
    try:
        url = await client.create_checkout(
            plan=payload.plan,
            success_url=str(payload.success_url),
            cancel_url=str(payload.cancel_url),
        )
    except (PolarClientError, XPayClientError) as exc:
        raise HTTPException(
            status_code=HTTPStatus.BAD_GATEWAY, detail=str(exc)
        ) from exc
    finally:
        await client.close()
    return CheckoutResponse(url=url)


@router.get("/usage")
async def get_usage(
    db: AsyncSession = Depends(get_db),
    org_id: UUID = Depends(get_org_id),
):
    """Current credit-quota state for the caller's organization.

    Returns ``{plan, credits_used, credits_limit, warning, at_limit,
    remaining, events[]}``.
    """
    manager = BillingManager(db, org_id)
    return await manager.quota_status()
