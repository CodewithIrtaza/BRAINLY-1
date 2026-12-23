"""Live test for Polar.sh."""

import os
import pytest
import httpx


@pytest.mark.live
@pytest.mark.skipif(
    not os.getenv("POLAR_ACCESS_TOKEN"),
    reason="POLAR_ACCESS_TOKEN not set - skipping live Polar test",
)
async def test_polar_products():
    """Test Polar: GET /v1/products."""
    headers = {"Authorization": f"Bearer {os.environ['POLAR_ACCESS_TOKEN']}"}
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("https://api.polar.sh/v1/products", headers=headers)
            response.raise_for_status()
            data = response.json()
            assert "items" in data
            print("OK: GET /v1/products")
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        raise