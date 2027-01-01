"""Billing routes - placeholder."""

from fastapi import APIRouter

router = APIRouter(prefix="", tags=["billing"])


@router.get("/portal")
async def get_portal():
    return {"message": "Not implemented"}


@router.get("/usage")
async def get_usage():
    return {"message": "Not implemented"}
