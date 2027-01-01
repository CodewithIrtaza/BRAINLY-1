#!/usr/bin/env python
"""Live check for Polar.sh."""

import asyncio
import os
import sys

import httpx


async def main():
    token = os.getenv("POLAR_ACCESS_TOKEN")
    if not token:
        print("SKIP: POLAR_ACCESS_TOKEN not set")
        return 0

    headers = {"Authorization": f"Bearer {token}"}
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get("https://api.polar.sh/v1/products", headers=headers)
            resp.raise_for_status()
            data = resp.json()
            assert "items" in data
            print(f"OK: GET /v1/products ({len(data['items'])} products)")
            return 0
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
