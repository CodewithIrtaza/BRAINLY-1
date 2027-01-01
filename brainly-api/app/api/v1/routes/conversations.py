"""Conversations routes (T15: message flagging)."""

from http import HTTPStatus
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_db, get_org_id
from app.models.messages import AuditLog, Message

router = APIRouter(prefix="", tags=["conversations"])


class FlagResponse(BaseModel):
    message_id: UUID
    flagged: bool


@router.get("")
async def list_conversations():
    return {"message": "Not implemented"}


@router.get("/{conversation_id}")
async def get_conversation(conversation_id: str):
    return {"message": "Not implemented"}


@router.post("/messages/{message_id}/flag", response_model=FlagResponse)
async def flag_message(
    message_id: UUID,
    db: AsyncSession = Depends(get_db),
    org_id: UUID = Depends(get_org_id),
) -> FlagResponse:
    """Flag a message for answer-quality review (org-scoped).

    Sets ``message.flagged = True`` and writes an audit-log entry. The query is
    filtered by ``org_id`` so org A cannot flag org B's messages.
    """
    result = await db.execute(
        select(Message).where(Message.id == message_id, Message.org_id == org_id)
    )
    message = result.scalar()
    if message is None:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail="Message not found"
        )
    message.flagged = True
    db.add(
        AuditLog(
            id=uuid4(),
            org_id=org_id,
            action="message.flagged",
            after={"message_id": str(message_id), "flagged": True},
        )
    )
    await db.commit()
    return FlagResponse(message_id=message_id, flagged=True)
