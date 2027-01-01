#!/usr/bin/env python
"""Live check for OpenAI API."""

import asyncio
import os
import sys

from openai import AsyncOpenAI


async def main():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("SKIP: OPENAI_API_KEY not set")
        return 0

    client = AsyncOpenAI(api_key=api_key)
    try:
        # GET /v1/models
        models = await client.models.list()
        print(f"OK: GET /v1/models ({len(models.data)} models)")

        # 1 chat completion (5 tokens)
        resp = await client.chat.completions.create(
            model="gpt-4o-mini",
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
