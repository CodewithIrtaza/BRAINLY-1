"""Live test for Upstash Redis."""

import os
import pytest
import redis.asyncio as redis


@pytest.mark.live
@pytest.mark.skipif(
    not os.getenv("REDIS_URL"),
    reason="REDIS_URL not set - skipping live Upstash test",
)
async def test_upstash_ping():
    """Test Upstash: PING."""
    client = redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
    
    try:
        result = await client.ping()
        assert result is True
        print("OK: PING")
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        raise
    finally:
        await client.close()