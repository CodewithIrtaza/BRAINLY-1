"""XPay by PostEx billing client (T12).

One module per external service (saas-guardrails). Creates XPay checkout
sessions for PKR payments (JazzCash, Easypaisa, Raast, cards, bank). Sets a
timeout and retries transient failures. Logs status codes only -- never
secrets or customer data.
"""

from __future__ import annotations

import logging
from typing import Any

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

logger = logging.getLogger(__name__)

XPAY_API_BASE = "https://api.xpay.postex.com/v1"

PLAN_PRICE_IDS: dict[str, str] = {
    "starter": "xpay_price_starter_monthly",
    "growth": "xpay_price_growth_monthly",
}


class XPayClientError(Exception):
    """Raised when the XPay API returns an error."""


class XPayClient:
    """Client for XPay checkout sessions."""

    def __init__(self, api_key: str, base_url: str = XPAY_API_BASE):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self._client = httpx.AsyncClient(
            timeout=httpx.Timeout(15.0, connect=5.0),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
        )

    async def close(self) -> None:
        await self._client.aclose()

    @retry(
        retry=retry_if_exception_type((httpx.RequestError, httpx.HTTPStatusError)),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=8),
    )
    async def create_checkout(
        self,
        plan: str,
        success_url: str,
        cancel_url: str,
        customer_email: str | None = None,
    ) -> str:
        """Create an XPay checkout session and return its hosted URL.

        Retries network errors and 5xx responses; 4xx (client) errors are not
        retried and are surfaced as :class:`XPayClientError`.
        """
        price_id = PLAN_PRICE_IDS.get(plan)
        if not price_id:
            raise XPayClientError(
                f"Unknown plan {plan!r}; allowed: {list(PLAN_PRICE_IDS)}"
            )

        body: dict[str, Any] = {
            "price_id": price_id,
            "quantity": 1,
            "success_url": success_url,
            "cancel_url": cancel_url,
        }
        if customer_email:
            body["customer_email"] = customer_email

        resp = await self._client.post(
            f"{self.base_url}/checkouts", json=body
        )
        logger.info("xpay.checkout.status", plan=plan, status=resp.status_code)
        resp.raise_for_status()
        data = resp.json()
        url = data.get("url") or data.get("checkout_url")
        if not url:
            raise XPayClientError("XPay checkout response missing checkout URL")
        return url

    async def create_portal_session(
        self, customer_id: str, return_url: str
    ) -> str:
        """Create an XPay customer-portal session and return its URL."""
        resp = await self._client.post(
            f"{self.base_url}/customers/{customer_id}/portal",
            json={"return_url": return_url},
        )
        logger.info("xpay.portal.status", status=resp.status_code)
        if resp.status_code >= 400:
            raise XPayClientError(
                f"XPay portal failed: HTTP {resp.status_code}"
            )
        data = resp.json()
        url = data.get("url") or data.get("portal_url")
        if not url:
            raise XPayClientError("XPay portal response missing portal URL")
        return url
