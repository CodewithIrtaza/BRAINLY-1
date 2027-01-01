#!/usr/bin/env python
"""Live check for XPay by PostEx."""

import asyncio
import os
import sys

import httpx


async def main():
    api_key = os.getenv("XPAY_API_KEY")
    if not api_key:
        print("SKIP: XPAY_API_KEY not set")
        return 0

    headers = {"Authorization": f"Bearer {api_key}"}
    base_url = os.getenv("XPAY_BASE_URL", "https://api.xpay.com.pk")
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(f"{base_url}/api/v1/health", headers=headers)
            resp.raise_for_status()
            print("OK: GET /api/v1/health")
            return 0
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
