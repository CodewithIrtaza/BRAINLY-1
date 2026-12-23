"""Live test for PostHog (self-hosted)."""

import os
import pytest
import httpx


@pytest.mark.live
@pytest.mark.skipif(
    not all(os.getenv(k) for k in ["POSTHOG_API_KEY", "POSTHOG_HOST"]),
    reason="PostHog credentials not set - skipping live PostHog test",
)
async def test_posthog_projects():
    """Test PostHog: GET /api/projects/."""
    headers = {"Authorization": f"Bearer {os.environ['POSTHOG_API_KEY']}"}
    host = os.environ["POSTHOG_HOST"].rstrip("/")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{host}/api/projects/", headers=headers)
            response.raise_for_status()
            data = response.json()
            assert isinstance(data, list)
            print("OK: GET /api/projects/")
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        raise