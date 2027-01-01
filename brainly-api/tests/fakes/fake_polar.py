"""Fake Polar.sh for tests (T11).

Stands in for Polar's API so the checkout flow is tested hermetically:
no network, no real Polar credentials, no real checkout created.
"""

from __future__ import annotations

from typing import Any


class FakePolar:
    """Records checkout/portal calls and returns canned responses."""

    def __init__(self) -> None:
        self.checkouts: list[dict[str, Any]] = []
        self.portals: list[dict[str, Any]] = []
        self.checkout_url = "https://polar.sh/checkout/test-session"

    async def create_checkout(self, payload: dict[str, Any]) -> str:
        """Accept a checkout request and return a fake checkout URL."""
        self.checkouts.append(dict(payload))
        return self.checkout_url

    async def create_portal_session(self, payload: dict[str, Any]) -> str:
        """Accept a portal request and return a fake portal URL."""
        self.portals.append(dict(payload))
        return "https://polar.sh/customer-portal/test-session"

    @property
    def last_checkout(self) -> dict[str, Any] | None:
        return self.checkouts[-1] if self.checkouts else None
