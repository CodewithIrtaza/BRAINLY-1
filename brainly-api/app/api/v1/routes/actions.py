"""Actions routes (T16): list, create, patch, delete actions for the caller's org."""

from datetime import UTC, datetime
from http import HTTPStatus
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_db, get_org_id
from app.models.actions import Action
from app.schemas.actions import ActionCreate, ActionPatch, ActionResponse

router = APIRouter(prefix="", tags=["actions"])


@router.get("", response_model=dict)
async def list_actions(
    db: AsyncSession = Depends(get_db),
    org_id: UUID = Depends(get_org_id),
) -> dict:
    """List the caller's org actions."""
    result = await db.execute(
        select(Action).where(Action.org_id == org_id).order_by(Action.created_at.desc())
    )
    actions = result.scalars().all()
    return {
        "items": [
            ActionResponse(
                id=a.id,
                org_id=a.org_id,
                type=a.type,
                config=a.config,
                enabled=a.enabled,
                created_at=a.created_at.isoformat(),
            )
            for a in actions
        ],
        "total": len(actions),
    }


@router.post("", status_code=HTTPStatus.CREATED, response_model=ActionResponse)
async def create_action(
    payload: ActionCreate,
    db: AsyncSession = Depends(get_db),
    org_id: UUID = Depends(get_org_id),
) -> ActionResponse:
    """Create an action for the caller's org."""
    action = Action(
        id=uuid4(),
        org_id=org_id,
        type=payload.type,
        config=payload.config,
        enabled=payload.enabled,
        created_at=datetime.now(UTC),
    )
    db.add(action)
    await db.commit()
    return ActionResponse(
        id=action.id,
        org_id=action.org_id,
        type=action.type,
        config=action.config,
        enabled=action.enabled,
        created_at=action.created_at.isoformat(),
    )


@router.patch("/{action_id}", response_model=ActionResponse)
async def update_action(
    action_id: UUID,
    payload: ActionPatch,
    db: AsyncSession = Depends(get_db),
    org_id: UUID = Depends(get_org_id),
) -> ActionResponse:
    """Partially update an action owned by the caller's org (404 if not found or not owned)."""
    result = await db.execute(select(Action).where(Action.id == action_id, Action.org_id == org_id))
    action = result.scalars().first()
    if action is None:
        raise HTTPException(status_code=HTTPStatus.NOT_FOUND, detail="Action not found")

    if payload.config is not None:
        action.config = payload.config
    if payload.enabled is not None:
        action.enabled = payload.enabled
    if payload.type is not None:
        action.type = payload.type

    await db.commit()
    return ActionResponse(
        id=action.id,
        org_id=action.org_id,
        type=action.type,
        config=action.config,
        enabled=action.enabled,
        created_at=action.created_at.isoformat(),
    )


@router.delete("/{action_id}", response_model=dict)
async def delete_action(
    action_id: UUID,
    db: AsyncSession = Depends(get_db),
    org_id: UUID = Depends(get_org_id),
) -> dict:
    """Delete an action owned by the caller's org (404 if not found or not owned)."""
    result = await db.execute(select(Action).where(Action.id == action_id, Action.org_id == org_id))
    action = result.scalars().first()
    if action is None:
        raise HTTPException(status_code=HTTPStatus.NOT_FOUND, detail="Action not found")

    await db.delete(action)
    await db.commit()
    return {"message": "deleted"}
