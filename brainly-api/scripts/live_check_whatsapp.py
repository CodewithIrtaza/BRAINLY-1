#!/usr/bin/env python
"""Live check for Meta WhatsApp Cloud API."""

import asyncio
import os
import sys

import httpx


async def main():
    app_id = os.getenv("WHATSAPP_APP_ID")
    app_secret = os.getenv("WHATSAPP_APP_SECRET")
    if not (app_id and app_secret):
        print("SKIP: WhatsApp credentials not set")
        return 0

    try:
        async with httpx.AsyncClient() as client:
            # Get access token
            token_resp = await client.get(
                "https://graph.facebook.com/oauth/access_token",
                params={
                    "client_id": app_id,
                    "client_secret": app_secret,
                    "grant_type": "client_credentials",
                },
            )
            token_resp.raise_for_status()
            access_token = token_resp.json()["access_token"]

            # Verify token works
            me_resp = await client.get(
                "https://graph.facebook.com/v20.0/me",
                params={"access_token": access_token},
            )
            me_resp.raise_for_status()
            print("OK: WhatsApp access token valid")
            return 0
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
