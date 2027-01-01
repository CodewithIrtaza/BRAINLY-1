"""Credit tracking and quota management (T10).

Every AI message (1 credit), action (5 credits), or WhatsApp message
(2 credits) deducts from the organization's monthly credit budget.
A soft warning fires at 80% of the limit; requests return QUOTA_EXCEEDED
(409) once the limit is reached.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from sqlalchemy import select

from app.core.database import AsyncSession
from app.models.billing import UsageEvent
from app.models.core import Organization

WARNING_PCT = Decimal("0.80")

CREDIT_COSTS: dict[str, int] = {
    "message": 1,
    "action": 5,
    "whatsapp": 2,
}

VALID_EVENT_TYPES = frozenset(CREDIT_COSTS)


class QuotaExceeded(Exception):
    """Raised when a credit-deduction would exceed the monthly budget."""

    status_code = 409
    code = "QUOTA_EXCEEDED"


class BillingManager:
    """Tracks and enforces per-organization monthly credit quotas."""

    def __init__(self, session: AsyncSession, org_id):
        self.session = session
        self.org_id = org_id

    def credit_cost(self, event_type: str) -> int:
        """Credits charged for one event of ``event_type``."""
        if event_type not in VALID_EVENT_TYPES:
            raise ValueError(
                f"Unknown billing event type {event_type!r}; "
                f"allowed: {sorted(VALID_EVENT_TYPES)}"
            )
        return CREDIT_COSTS[event_type]

    async def _get_org(self) -> Organization:
        result = await self.session.execute(
            select(Organization).where(Organization.id == self.org_id)
        )
        org = result.scalar()
        if org is None:
            from fastapi import HTTPException, status

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found"
            )
        return org

    async def record_usage(self, event_type: str, metadata=None) -> dict[str, Any]:
        """Deduct credits for one event and return the updated quota state.

        Raises :class:`QuotaExceeded` when the deduction would exceed the
        monthly budget, so callers can map it to HTTP 409.
        """
        cost = self.credit_cost(event_type)
        org = await self._get_org()
        if org.credits_used + cost > org.credits_monthly:
            raise QuotaExceeded()
        org.credits_used += cost
        event = UsageEvent(
            org_id=self.org_id,
            event_type=event_type,
            credits=cost,
            source_metadata=metadata or {},
        )
        self.session.add(event)
        await self.session.flush()
        return self._quota_dict(org)

    async def quota_status(self, include_events: bool = True) -> dict[str, Any]:
        """Current quota state for the organization."""
        org = await self._get_org()
        events = None
        if include_events:
            result = await self.session.execute(
                select(UsageEvent).where(UsageEvent.org_id == self.org_id)
            )
            events = result.scalars().all()
        return self._quota_dict(org, events)

    def _quota_dict(
        self, org: Organization, events=None
    ) -> dict[str, Any]:
        used = org.credits_used
        limit = org.credits_monthly
        ratio = (Decimal(used) / Decimal(limit)) if limit else Decimal(0)
        warning = ratio >= WARNING_PCT and used < limit
        return {
            "plan": org.plan,
            "credits_used": used,
            "credits_limit": limit,
            "warning": bool(warning),
            "at_limit": used >= limit,
            "remaining": max(limit - used, 0),
            "events": [
                {"event_type": e.event_type, "credits": e.credits}
                for e in (events or [])
            ],
        }
