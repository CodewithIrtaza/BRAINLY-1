"""Fake XPay for tests (T12).

Stands in for XPay's API so the checkout and webhook flows are tested
hermetically: no network, no real XPay credentials, no real payment.
"""

from __future__ import annotations

from typing import Any


class FakeXPay:
    """Records checkout calls and returns canned responses."""

    def __init__(self) -> None:
        self.checkouts: list[dict[str, Any]] = []
        self.checkout_url = "https://xpay.postex.com/checkout/test-session"

    async def create_checkout(self, payload: dict[str, Any]) -> str:
        """Accept a checkout request and return a fake checkout URL."""
        self.checkouts.append(dict(payload))
        return self.checkout_url

    @property
    def last_checkout(self) -> dict[str, Any] | None:
        return self.checkouts[-1] if self.checkouts else None
