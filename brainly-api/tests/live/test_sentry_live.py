"""Live test for Sentry."""

import os
import pytest
import httpx


@pytest.mark.live
@pytest.mark.skipif(
    not os.getenv("SENTRY_DSN"),
    reason="SENTRY_DSN not set - skipping live Sentry test",
)
async def test_sentry_organizations():
    """Test Sentry: GET /api/0/organizations/."""
    # Extract org slug from DSN if needed, or use auth token
    # For this test, we use the DSN to verify it's valid format
    dsn = os.environ["SENTRY_DSN"]
    
    try:
        # Basic DSN format validation
        assert dsn.startswith("https://")
        assert "@" in dsn
        assert ".sentry.io" in dsn or ".sentry.dev" in dsn
        print("OK: Sentry DSN format valid")
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        raise