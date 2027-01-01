"""Billing routes (T10: usage; T11: Polar checkout; portal in T13)."""

from http import HTTPStatus
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, HttpUrl
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_db, get_org_id
from app.core.config import settings
from app.services.billing.manager import BillingManager
from app.services.billing.polar_client import PolarClient, PolarClientError

router = APIRouter(prefix="", tags=["billing"])


class CheckoutRequest(BaseModel):
    """Request to start a checkout session for a paid plan."""

    provider: str = Field(min_length=1, max_length=32)
    plan: str = Field(min_length=1, max_length=32)
    success_url: HttpUrl
    cancel_url: HttpUrl


class CheckoutResponse(BaseModel):
    url: str


@router.get("/portal")
async def get_portal():
    return {"message": "Not implemented"}


@router.post("/checkout", response_model=CheckoutResponse)
async def create_checkout(
    payload: CheckoutRequest,
    db: AsyncSession = Depends(get_db),
    org_id: UUID = Depends(get_org_id),
) -> CheckoutResponse:
    """Start a checkout session and return the provider's hosted checkout URL.

    Only ``provider:"polar"`` is implemented in T11 (fake Polar first).
    """
    if payload.provider != "polar":
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail=f"Provider {payload.provider!r} not implemented",
        )
    if payload.plan not in ("starter", "growth"):
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail=f"Plan {payload.plan!r} not available for checkout",
        )

    token = settings.get_required("POLAR_ACCESS_TOKEN")
    client = PolarClient(access_token=token)
    try:
        url = await client.create_checkout(
            plan=payload.plan,
            success_url=str(payload.success_url),
            cancel_url=str(payload.cancel_url),
        )
    except PolarClientError as exc:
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
