"""Analytics routes - placeholder."""

from fastapi import APIRouter

router = APIRouter(prefix="", tags=["analytics"])


@router.get("/summary")
async def get_summary():
    return {"message": "Not implemented"}


@router.get("/unanswered")
async def get_unanswered():
    return {"message": "Not implemented"}


@router.get("/intelligence")
async def get_intelligence():
    return {"message": "Not implemented"}
