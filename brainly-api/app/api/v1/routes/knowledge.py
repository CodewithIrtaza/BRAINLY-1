"""Knowledge source routes (T03)."""

from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_db, get_org_id
from app.models.core import KnowledgeSource
from app.schemas.knowledge import SourceCreate, SourceResponse

router = APIRouter(prefix="", tags=["knowledge"])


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
