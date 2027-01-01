#!/usr/bin/env python
"""Live check for Upstash Redis."""

import asyncio
import os
import sys

import redis.asyncio as redis


async def main():
    redis_url = os.getenv("REDIS_URL")
    if not redis_url:
        print("SKIP: REDIS_URL not set")
        return 0

    client = redis.from_url(redis_url, decode_responses=True)
    try:
        result = await client.ping()
        assert result is True
        print("OK: PING")
        return 0
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        return 1
    finally:
        await client.close()


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
