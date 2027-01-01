"""Billing routes (T10: usage; portal implemented in T13)."""

from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_db, get_org_id
from app.services.billing.manager import BillingManager

router = APIRouter(prefix="", tags=["billing"])


@router.get("/portal")
async def get_portal():
    return {"message": "Not implemented"}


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
