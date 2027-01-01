"""Org routes - placeholder."""

from fastapi import APIRouter

router = APIRouter(prefix="", tags=["org"])


@router.get("")
async def get_org():
    return {"message": "Not implemented"}


@router.patch("")
async def update_org():
    return {"message": "Not implemented"}
