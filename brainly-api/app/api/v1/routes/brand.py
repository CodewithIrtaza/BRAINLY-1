"""Brand routes - placeholder."""

from fastapi import APIRouter

router = APIRouter(prefix="", tags=["brand"])


@router.post("/detect")
async def detect_brand():
    return {"message": "Not implemented"}
