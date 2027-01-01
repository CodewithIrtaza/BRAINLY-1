"""Knowledge source routes (T03)."""

from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_db, get_org_id
from app.models.core import KnowledgeSource
from app.schemas.knowledge import SourceCreate, SourceResponse

router = APIRouter(prefix="", tags=["knowledge"])


@router.get("/sources", response_model=dict)
async def list_sources(
    db: AsyncSession = Depends(get_db),
    org_id: UUID = Depends(get_org_id),
) -> dict:
    """List knowledge sources for the caller's org."""
    result = await db.execute(select(KnowledgeSource).where(KnowledgeSource.org_id == org_id))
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
