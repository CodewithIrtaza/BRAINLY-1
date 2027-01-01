#!/usr/bin/env python
"""Live check for PostHog (self-hosted)."""

import asyncio
import os
import sys

import httpx


async def main():
    api_key = os.getenv("POSTHOG_API_KEY")
    host = os.getenv("POSTHOG_HOST")
    if not (api_key and host):
        print("SKIP: POSTHOG_API_KEY or POSTHOG_HOST not set")
        return 0

    headers = {"Authorization": f"Bearer {api_key}"}
    host = host.rstrip("/")
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(f"{host}/api/projects/", headers=headers)
            resp.raise_for_status()
            data = resp.json()
            assert isinstance(data, list)
            print(f"OK: GET /api/projects/ ({len(data)} projects)")
            return 0
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
