"""Org routes (T17: PATCH writes an audit-log entry with before/after)."""

from http import HTTPStatus
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_db, get_org_id
from app.models.core import Organization
from app.models.messages import AuditLog
from app.schemas.org import OrganizationPatch, OrganizationResponse

router = APIRouter(prefix="", tags=["org"])


@router.get("", response_model=OrganizationResponse)
async def get_org(
    db: AsyncSession = Depends(get_db), org_id: UUID = Depends(get_org_id)
) -> OrganizationResponse:
    """Get the caller's organization."""
    result = await db.execute(select(Organization).where(Organization.id == org_id))
    org = result.scalars().first()
    if org is None:
        raise HTTPException(status_code=HTTPStatus.NOT_FOUND, detail="Organization not found")
    return OrganizationResponse(
        id=org.id,
        name=org.name,
        slug=org.slug,
        branding=org.branding,
        settings=org.settings,
        plan=org.plan,
        credits_monthly=org.credits_monthly,
        credits_used=org.credits_used,
    )


@router.patch("", response_model=OrganizationResponse)
async def update_org(
    payload: OrganizationPatch,
    db: AsyncSession = Depends(get_db),
    org_id: UUID = Depends(get_org_id),
) -> OrganizationResponse:
    """Update the caller's org and write an audit-log entry with before/after."""
    result = await db.execute(select(Organization).where(Organization.id == org_id))
    org = result.scalars().first()
    if org is None:
        raise HTTPException(status_code=HTTPStatus.NOT_FOUND, detail="Organization not found")

    before = {
        "name": org.name,
        "slug": org.slug,
        "branding": org.branding,
        "settings": org.settings,
    }
    after = dict(before)

    if payload.name is not None:
        org.name = payload.name
        after["name"] = payload.name
    if payload.slug is not None:
        org.slug = payload.slug
        after["slug"] = payload.slug
    if payload.branding is not None:
        org.branding = payload.branding
        after["branding"] = payload.branding
    if payload.settings is not None:
        org.settings = payload.settings
        after["settings"] = payload.settings

    db.add(
        AuditLog(
            id=uuid4(),
            org_id=org_id,
            actor_user_id=None,
            action="org.updated",
            before=before,
            after=after,
        )
    )
    await db.commit()
    return OrganizationResponse(
        id=org.id,
        name=org.name,
        slug=org.slug,
        branding=org.branding,
        settings=org.settings,
        plan=org.plan,
        credits_monthly=org.credits_monthly,
        credits_used=org.credits_used,
    )
