"""Actions routes - placeholder."""

from fastapi import APIRouter

router = APIRouter(prefix="", tags=["actions"])


@router.get("")
async def list_actions():
    return {"message": "Not implemented"}


@router.post("")
async def create_action():
    return {"message": "Not implemented"}


@router.post("/execute")
async def execute_action():
    return {"message": "Not implemented"}
