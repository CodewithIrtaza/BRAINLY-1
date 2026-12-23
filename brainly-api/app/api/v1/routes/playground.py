"""Playground routes - placeholder."""

from fastapi import APIRouter

router = APIRouter(prefix="", tags=["playground"])


@router.post("/ask")
async def ask():
    return {"message": "Not implemented"}