"""Conversations routes - placeholder."""

from fastapi import APIRouter

router = APIRouter(prefix="", tags=["conversations"])


@router.get("")
async def list_conversations():
    return {"message": "Not implemented"}


@router.get("/{conversation_id}")
async def get_conversation(conversation_id: str):
    return {"message": "Not implemented"}
