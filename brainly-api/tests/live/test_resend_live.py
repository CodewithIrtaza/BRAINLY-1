"""Live test for Resend Email."""

import os
import pytest
from resend import Emails


@pytest.mark.live
@pytest.mark.skipif(
    not os.getenv("RESEND_API_KEY"),
    reason="RESEND_API_KEY not set - skipping live Resend test",
)
async def test_resend_domains():
    """Test Resend: GET /domains."""
    try:
        import resend
        resend.api_key = os.environ["RESEND_API_KEY"]
        
        domains = resend.Domains.list()
        assert "data" in domains
        print("OK: GET /domains")
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        raise