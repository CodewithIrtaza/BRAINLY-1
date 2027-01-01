"""Widget routes - placeholder."""

from fastapi import APIRouter

router = APIRouter(prefix="", tags=["widget"])


@router.get("/config")
async def get_widget_config():
    return {"message": "Not implemented"}


@router.post("/conversations")
async def create_conversation():
    return {"message": "Not implemented"}
