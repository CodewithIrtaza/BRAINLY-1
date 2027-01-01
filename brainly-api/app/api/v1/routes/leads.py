"""Leads routes - placeholder."""

from fastapi import APIRouter

router = APIRouter(prefix="", tags=["leads"])


@router.get("")
async def list_leads():
    return {"message": "Not implemented"}


@router.patch("/{lead_id}")
async def update_lead(lead_id: str):
    return {"message": "Not implemented"}
