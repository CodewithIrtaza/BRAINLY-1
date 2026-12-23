"""Live test for XPay by PostEx."""

import os
import pytest
import httpx


@pytest.mark.live
@pytest.mark.skipif(
    not os.getenv("XPAY_API_KEY"),
    reason="XPAY_API_KEY not set - skipping live XPay test",
)
async def test_xpay_health():
    """Test XPay: GET /api/v1/health."""
    headers = {"Authorization": f"Bearer {os.environ['XPAY_API_KEY']}"}
    base_url = os.getenv("XPAY_BASE_URL", "https://api.xpay.com.pk")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{base_url}/api/v1/health", headers=headers)
            response.raise_for_status()
            print("OK: GET /api/v1/health")
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        raise