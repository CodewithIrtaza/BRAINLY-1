#!/usr/bin/env python
"""Live check for Groq API."""

import asyncio
import os
import sys

from groq import AsyncGroq


async def main():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print("SKIP: GROQ_API_KEY not set")
        return 0

    client = AsyncGroq(api_key=api_key)
    try:
        models = await client.models.list()
        print(f"OK: GET /openai/v1/models ({len(models.data)} models)")

        resp = await client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": "ok"}],
            max_tokens=5,
        )
        print(f"OK: Chat completion ({resp.usage.total_tokens} tokens)")
        return 0
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        return 1
    finally:
        await client.close()


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
