"""Polar.sh billing client (T11).

One module per external service (saas-guardrails). Creates Polar checkout
sessions and customer-portal sessions. Sets a timeout and retries transient
failures. Logs status codes only -- never secrets or customer data.
"""

from __future__ import annotations

import logging
from typing import Any

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

logger = logging.getLogger(__name__)

POLAR_API_BASE = "https://api.polar.sh/v1"

# Polar price IDs per plan (configured in the Polar dashboard).
PLAN_PRICE_IDS: dict[str, str] = {
    "starter": "price_starter_monthly",
    "growth": "price_growth_monthly",
}


class PolarClientError(Exception):
    """Raised when the Polar API returns an error."""


class PolarClient:
    """Client for Polar.sh checkout and portal sessions."""

    def __init__(self, access_token: str, base_url: str = POLAR_API_BASE):
        self.access_token = access_token
        self.base_url = base_url.rstrip("/")
        self._client = httpx.AsyncClient(
            timeout=httpx.Timeout(15.0, connect=5.0),
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
            },
        )

    async def close(self) -> None:
        await self._client.aclose()

    def _headers(self, idempotency_key: str | None = None) -> dict[str, str]:
        headers: dict[str, str] = {}
        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key
        return headers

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
        """Create a Polar checkout session and return its hosted URL.

        Retries network errors and 5xx responses; 4xx (client) errors are not
        retried and are surfaced as :class:`PolarClientError`.
        """
        price_id = PLAN_PRICE_IDS.get(plan)
        if not price_id:
            raise PolarClientError(f"Unknown plan {plan!r}; allowed: {list(PLAN_PRICE_IDS)}")

        body: dict[str, Any] = {
            "products": [{"price_id": price_id, "quantity": 1}],
            "success_url": success_url,
            "cancel_url": cancel_url,
        }
        if customer_email:
            body["customer_email"] = customer_email

        resp = await self._client.post(
            f"{self.base_url}/checkouts", json=body, headers=self._headers()
        )
        logger.info("polar.checkout.status", plan=plan, status=resp.status_code)
        if resp.status_code >= 400:
            raise PolarClientError(
                f"Polar checkout failed: HTTP {resp.status_code}"
            )
        data = resp.json()
        url = data.get("url") or data.get("checkout_url")
        if not url:
            raise PolarClientError("Polar checkout response missing checkout URL")
        return url

    async def create_portal_session(
        self, customer_id: str, return_url: str
    ) -> str:
        """Create a Polar customer-portal session and return its URL."""
        resp = await self._client.post(
            f"{self.base_url}/customers/{customer_id}/portal",
            json={"return_url": return_url},
            headers=self._headers(),
        )
        logger.info("polar.portal.status", status=resp.status_code)
        if resp.status_code >= 400:
            raise PolarClientError(
                f"Polar portal failed: HTTP {resp.status_code}"
            )
        data = resp.json()
        url = data.get("url") or data.get("portal_url")
        if not url:
            raise PolarClientError("Polar portal response missing portal URL")
        return url
