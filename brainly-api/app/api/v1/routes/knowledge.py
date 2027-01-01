"""Knowledge source routes (T03)."""

from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_db, get_org_id
from app.models.core import KnowledgeSource
from app.schemas.knowledge import FAQCreate, FAQResponse, SourceCreate, SourceResponse

router = APIRouter(prefix="", tags=["knowledge"])


@router.get("/sources", response_model=dict)
async def list_sources(
    db: AsyncSession = Depends(get_db),
    org_id: UUID = Depends(get_org_id),
    status: str | None = Query(None, description="Filter by source status"),
    limit: int = Query(50, ge=1, le=100, description="Max items to return"),
    offset: int = Query(0, ge=0, description="Items to skip"),
) -> dict:
    """List knowledge sources for the caller's org."""
    query = select(KnowledgeSource).where(KnowledgeSource.org_id == org_id)
    if status:
        query = query.where(KnowledgeSource.status == status)
    query = query.offset(offset).limit(limit)
    result = await db.execute(query)
    sources = result.scalars().all()
    return {
        "items": [SourceResponse(id=s.id, status=s.status) for s in sources],
        "total": len(sources),
    }


@router.post(
    "/sources",
    status_code=status.HTTP_201_CREATED,
    response_model=SourceResponse,
)
async def create_source(
    payload: SourceCreate,
    db: AsyncSession = Depends(get_db),
    org_id: UUID = Depends(get_org_id),
) -> SourceResponse:
    """Create a knowledge source for the caller's org (status=processing)."""
    source = KnowledgeSource(
        id=uuid4(),
        org_id=org_id,
        type=payload.type,
        url_or_path=str(payload.url),
        status="processing",
    )
    db.add(source)
    await db.commit()
    return SourceResponse(id=source.id, status=source.status)


@router.post(
    "/faqs",
    status_code=status.HTTP_201_CREATED,
    response_model=FAQResponse,
)
async def create_faq(
    payload: FAQCreate,
    db: AsyncSession = Depends(get_db),
    org_id: UUID = Depends(get_org_id),
) -> FAQResponse:
    """Approve/append an FAQ as a knowledge source for the caller's org.

    Stored as a ``knowledge_sources`` row of type ``faq`` with the Q/A and
    source references in its metadata.
    """
    source = KnowledgeSource(
        id=uuid4(),
        org_id=org_id,
        type="faq",
        url_or_path=payload.question,
        status="ready",
        source_metadata={
            "question": payload.question,
            "answer": payload.answer,
            "source_ids": [str(s) for s in payload.source_ids],
        },
    )
    db.add(source)
    await db.commit()
    return FAQResponse(id=source.id)
