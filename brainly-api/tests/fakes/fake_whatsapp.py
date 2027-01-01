"""Fake WhatsApp Cloud API for tests (T09).

Stands in for Meta's Graph API so the WhatsApp client can be tested
hermetically: no network, no secrets, no real template submission.
"""

from __future__ import annotations

from typing import Any


class FakeWhatsApp:
    """Records submitted templates and webhooks, returns canned responses."""

    def __init__(self) -> None:
        self.sent_templates: list[dict[str, Any]] = []
        self.webhooks: list[dict[str, Any]] = []

    async def submit_template(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Accept a template submission (mirrors Meta's accepted response)."""
        self.sent_templates.append(dict(payload))
        return {"status": "accepted"}

    async def accept_webhook(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Parse and acknowledge an inbound webhook payload."""
        self.webhooks.append(dict(payload))
        return {"received": True}

    @property
    def last_template(self) -> dict[str, Any] | None:
        return self.sent_templates[-1] if self.sent_templates else None
