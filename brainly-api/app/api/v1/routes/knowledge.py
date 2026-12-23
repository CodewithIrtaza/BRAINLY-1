"""Knowledge routes - placeholder."""

from fastapi import APIRouter

router = APIRouter(prefix="", tags=["knowledge"])


@router.get("/sources")
async def list_sources():
    return {"message": "Not implemented"}


@router.post("/sources")
async def create_source():
    return {"message": "Not implemented"}