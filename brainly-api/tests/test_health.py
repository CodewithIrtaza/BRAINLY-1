"""Fast test for /healthz endpoint."""

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_healthz():
    """Test that /healthz returns the contract shape without external dependencies.

    With DATABASE_URL unset (local dev) the DB cannot be reached, so the endpoint
    must still return 200 with db:"disconnected" rather than 500ing.
    """
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/healthz")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["version"] == "1.0.0"
    assert data["db"] in ("connected", "disconnected")
