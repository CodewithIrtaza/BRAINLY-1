"""Exports routes - placeholder."""

from fastapi import APIRouter

router = APIRouter(prefix="", tags=["exports"])


@router.get("/conversations")
async def export_conversations():
    return {"message": "Not implemented"}
