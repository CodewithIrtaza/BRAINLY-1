#!/usr/bin/env python
"""Groq quota monitor.

Probes Groq with a 1-token chat completion and reports whether the free-tier
quota is healthy. Exit codes: 0 OK, 1 quota-limited or service error, 0 + SKIP
when ``GROQ_API_KEY`` is unset. Only status codes and request counts are
logged -- never user text or secrets.
"""

import asyncio
import os
import sys

from dotenv import load_dotenv
from groq import AsyncGroq

load_dotenv()


async def check_groq_quota(client) -> bool:
    """Return True if Groq is healthy (quota OK), False if limited or erroring.

    Logs the provider status code on failure, never request content.
    """
    try:
        await client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": "ok"}],
            max_tokens=1,
        )
        return True
    except Exception as exc:  # provider down / rate limit / timeout
        status = getattr(exc, "status_code", None) or getattr(exc, "http_status", None)
        print(f"GROQ quota check failed: {type(exc).__name__} status={status}")
        return False


async def main() -> int:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print("SKIP: GROQ_API_KEY not set")
        return 0

    client = AsyncGroq(api_key=api_key)
    try:
        healthy = await check_groq_quota(client)
        if healthy:
            print("OK: Groq quota available")
            return 0
        print("FAIL: Groq quota exceeded or service error")
        return 1
    finally:
        await client.close()


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
