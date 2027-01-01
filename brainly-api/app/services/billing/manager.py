"""Credit tracking and quota management (T10).

Every AI message (1 credit), action (5 credits), or WhatsApp message
(2 credits) deducts from the organization's monthly credit budget.
A soft warning fires at 80% of the limit; requests return QUOTA_EXCEEDED
(409) once the limit is reached.
"""

from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from sqlalchemy import select

from app.core.database import AsyncSession
from app.models.billing import Subscription, UsageEvent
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

    def __init__(self, session: AsyncSession, org_id: UUID):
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

    async def record_usage(
        self, event_type: str, metadata: dict | None = None
    ) -> dict[str, Any]:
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

    async def grant_credits(
        self, amount: int, reason: str, event_id: str | None = None
    ) -> dict[str, Any]:
        """Add ``amount`` credits to the org's monthly budget (billing state from webhook only).

        Increments ``credits_monthly`` (the budget), never ``credits_used`` (the
        consumed counter). Records a positive ``usage_events`` row.
        Idempotent: if ``event_id`` was already granted for this org, returns
        the current state without double-granting.
        """
        if amount <= 0:
            raise ValueError("grant amount must be positive")
        org = await self._get_org()

        # Idempotency: skip if this webhook event was already granted.
        if event_id is not None:
            existing = await self.session.execute(
                select(UsageEvent).where(
                    UsageEvent.org_id == self.org_id,
                    UsageEvent.event_type == "topup",
                )
            )
            for ev in existing.scalars().all():
                if (
                    isinstance(ev.source_metadata, dict)
                    and ev.source_metadata.get("event_id") == event_id
                ):
                    return self._quota_dict(org)

        org.credits_monthly += amount
        await self._record_topup_event(amount, reason, event_id)
        return self._quota_dict(org)

    async def _record_topup_event(
        self, amount: int, reason: str, event_id: str | None
    ) -> None:
        """Record a topup UsageEvent idempotently by event_id (audit trail only).

        Does not modify credits — callers set/increment ``credits_monthly``
        themselves. Safe to call multiple times with the same ``event_id``.
        """
        if event_id is None:
            return
        already = await self.session.execute(
            select(UsageEvent).where(
                UsageEvent.org_id == self.org_id,
                UsageEvent.event_type == "topup",
            )
        )
        for ev in already.scalars().all():
            md = ev.source_metadata if isinstance(ev.source_metadata, dict) else {}
            if md.get("event_id") == event_id:
                return
        self.session.add(
            UsageEvent(
                org_id=self.org_id,
                event_type="topup",
                credits=amount,
                source_metadata={"reason": reason, "event_id": event_id},
            )
        )
        await self.session.flush()

    async def set_subscription(
        self,
        provider: str,
        provider_subscription_id: str,
        plan: str,
        status: str,
        credits_granted: int,
        current_period_end: datetime | None = None,
        event_id: str | None = None,
    ) -> Subscription:
        """Create or update the org's subscription row (idempotent by provider id).

        Billing state comes only from verified webhooks, never from the client.
        Idempotent: a redelivered subscription.created will not double-grant
        credits because ``grant_credits`` tracks granted event ids.
        """
        org = await self._get_org()
        result = await self.session.execute(
            select(Subscription).where(
                Subscription.provider_subscription_id == provider_subscription_id
            )
        )
        sub = result.scalar()
        if sub is None:
            sub = Subscription(
                org_id=self.org_id,
                provider=provider,
                provider_subscription_id=provider_subscription_id,
                plan=plan,
                status=status,
                credits_granted=credits_granted,
                current_period_end=current_period_end,
            )
            self.session.add(sub)
        else:
            sub.plan = plan
            sub.status = status
            sub.credits_granted = credits_granted
            sub.current_period_end = current_period_end
            sub.updated_at = datetime.now(UTC)
        # Sync the org's plan and monthly credit budget from the subscription.
        # Only reset the monthly budget when credits are actually granted
        # (e.g. subscription.created / renewal), not on status-only updates
        # such as payment.failed.
        org.plan = plan
        if credits_granted > 0:
            org.credits_monthly = credits_granted
        await self.session.flush()

        # Record the grant as a topup usage event, idempotent by event_id
        # (audit trail only — the budget was set above, not incremented here).
        if credits_granted > 0 and event_id:
            await self._record_topup_event(
                credits_granted, f"{provider}.subscription.created", event_id
            )
        return sub

    async def quota_status(self, include_events: bool = True) -> dict[str, Any]:
        """Current quota state for the organization."""
        org = await self._get_org()
        events: list | None = None
        if include_events:
            result = await self.session.execute(
                select(UsageEvent).where(UsageEvent.org_id == self.org_id)
            )
            events = result.scalars().all()
        return self._quota_dict(org, events)

    def _quota_dict(
        self, org: Organization, events: list | None = None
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
