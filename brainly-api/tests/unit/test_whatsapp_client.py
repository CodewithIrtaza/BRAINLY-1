"""Unit tests for WhatsApp templates client + fake (T09).

Hermetic: no network, no real Meta credentials. The WhatsAppClient is
tested against a fake httpx transport and the FakeWhatsApp stands in for
Meta's Graph API.
"""

from types import SimpleNamespace

import httpx
import pytest

from app.services.channels.whatsapp.client import (
    TEMPLATE_NAMES,
    WhatsAppClient,
    build_template_payload,
)
from tests.fakes.fake_whatsapp import FakeWhatsApp


class _FakeResponse:
    def __init__(self, status_code: int, json_data: dict):
        self.status_code = status_code
        self._json = json_data

    def json(self) -> dict:
        return self._json

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise httpx.HTTPStatusError("error", request=SimpleNamespace(), response=self)


class _FakeAsyncClient:
    """Stand-in for httpx.AsyncClient that routes posts to the fake."""

    def __init__(self, *args, **kwargs):
        self._fake = None

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    async def post(self, url, *, json=None, headers=None, **kwargs):
        assert self._fake is not None
        result = await self._fake.submit_template(json)
        return _FakeResponse(200, result)


def test_build_template_payload_shape():
    payload = build_template_payload("+923000000000", "lead_alert", ["John", "wedding"])
    assert payload["messaging_product"] == "whatsapp"
    assert payload["to"] == "+923000000000"
    assert payload["type"] == "template"
    assert payload["template"]["name"] == "lead_alert"
    assert payload["template"]["language"] == {"code": "en"}
    assert payload["template"]["components"] == [
        {"type": "body", "parameters": [
            {"type": "text", "text": "John"},
            {"type": "text", "text": "wedding"},
        ]}
    ]


def test_build_template_payload_no_params():
    payload = build_template_payload("+923000000000", "quote")
    assert payload["template"]["components"] == []


def test_build_template_payload_unknown_template_raises():
    with pytest.raises(ValueError, match="Unknown WhatsApp template"):
        build_template_payload("+923000000000", "not_a_template")


def test_template_names_cover_required():
    assert set(TEMPLATE_NAMES) == {
        "lead_alert", "escalation", "booking_confirm", "order_status", "quote",
    }


@pytest.mark.asyncio
async def test_fake_submit_template_returns_accepted():
    fake = FakeWhatsApp()
    payload = build_template_payload("+923000000000", "escalation")
    result = await fake.submit_template(payload)
    assert result == {"status": "accepted"}
    assert fake.last_template == payload


@pytest.mark.asyncio
async def test_fake_accepts_webhook():
    fake = FakeWhatsApp()
    webhook = {"object": "whatsapp_business_account", "entry": []}
    result = await fake.accept_webhook(webhook)
    assert result == {"received": True}
    assert fake.webhooks == [webhook]


@pytest.mark.asyncio
async def test_client_send_template_success(monkeypatch):
    fake = FakeWhatsApp()
    transport = _FakeAsyncClient()
    transport._fake = fake
    monkeypatch.setattr(httpx, "AsyncClient", lambda *a, **k: transport)

    client = WhatsAppClient("123456789", "secret-access-token")
    result = await client.send_template("+923000000000", "booking_confirm", ["10 am"])

    assert result == {"status": "accepted"}
    assert fake.last_template["to"] == "+923000000000"
    assert fake.last_template["template"]["name"] == "booking_confirm"
    # params flow through
    assert fake.last_template["template"]["components"][0]["parameters"][0]["text"] == "10 am"


@pytest.mark.asyncio
async def test_client_send_template_unknown_template_raises_without_network():
    client = WhatsAppClient("123456789", "secret-access-token")
    with pytest.raises(ValueError, match="Unknown WhatsApp template"):
        await client.send_template("+923000000000", "not_a_template")
