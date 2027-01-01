"""WhatsApp Cloud API client for template messages (T09).

One module per external service (saas-guardrails). Builds and submits
WhatsApp template messages (lead_alert, escalation, booking_confirm,
order_status, quote) to the Meta Graph API.

Sets a timeout and retries on transient/5xx errors. Logs status codes only
-- never secrets or full user text.
"""

from __future__ import annotations

import logging
from typing import Any

import httpx
from tenacity import retry, retry_if_exception, stop_after_attempt, wait_exponential

logger = logging.getLogger(__name__)

# Templates approved / ready for submission via Meta Business Manager.
TEMPLATE_NAMES = (
    "lead_alert",
    "escalation",
    "booking_confirm",
    "order_status",
    "quote",
)

_GRAPH_VERSION = "v20.0"


def build_template_payload(
    to: str,
    template: str,
    params: list[str] | None = None,
) -> dict[str, Any]:
    """Build a WhatsApp template message request payload.

    Raises ValueError for an unknown template name (input validated at the
    boundary, per saas-guardrails).
    """
    if template not in TEMPLATE_NAMES:
        raise ValueError(f"Unknown WhatsApp template {template!r}; allowed: {TEMPLATE_NAMES}")
    components: list[dict[str, Any]] = []
    if params:
        components.append(
            {
                "type": "body",
                "parameters": [{"type": "text", "text": param} for param in params],
            }
        )
    return {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "template",
        "template": {
            "name": template,
            "language": {"code": "en"},
            "components": components,
        },
    }


def _retryable(exc: BaseException) -> bool:
    """Retry on network errors and 5xx (never on 4xx client errors)."""
    if isinstance(exc, httpx.RequestError):
        return True
    if isinstance(exc, httpx.HTTPStatusError) and exc.response is not None:
        return exc.response.status_code >= 500
    return False


class WhatsAppClient:
    """Client for submitting WhatsApp Cloud API template messages."""

    def __init__(self, phone_number_id: str, access_token: str):
        self.phone_number_id = phone_number_id
        self.access_token = access_token
        self._url = (
            f"https://graph.facebook.com/{_GRAPH_VERSION}/{phone_number_id}/messages"
        )

    @retry(
        retry=retry_if_exception(_retryable),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=8),
    )
    async def send_template(
        self,
        to: str,
        template: str,
        params: list[str] | None = None,
    ) -> dict[str, Any]:
        """Submit a template message. Retries transient/5xx failures."""
        payload = build_template_payload(to, template, params)
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
        }
        timeout = httpx.Timeout(10.0, connect=5.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(self._url, json=payload, headers=headers)
        # Log status code only -- never the access token or message body.
        logger.info("whatsapp.template.status", template=template, status=response.status_code)
        response.raise_for_status()
        return response.json()
