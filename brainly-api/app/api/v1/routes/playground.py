"""Playground ask route (T03)."""

from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_db, get_org_id
from app.schemas.playground import AskRequest, AskResponse
from app.services.knowledge.ingest import assemble_answer, retrieve_chunks

router = APIRouter(prefix="", tags=["playground"])


@router.post("/ask", response_model=AskResponse)
async def ask(
    payload: AskRequest,
    db: AsyncSession = Depends(get_db),
    org_id: UUID = Depends(get_org_id),
) -> AskResponse:
    """Answer a grounded question from the caller's org knowledge base."""
    chunks = await retrieve_chunks(db, org_id, payload.question)
    result = assemble_answer(chunks, payload.question)
    return AskResponse(**result)
