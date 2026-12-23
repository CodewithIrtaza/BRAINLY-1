"""Live test for OpenAI API."""

import os
import pytest
from openai import AsyncOpenAI


@pytest.mark.live
@pytest.mark.skipif(
    not os.getenv("OPENAI_API_KEY"),
    reason="OPENAI_API_KEY not set - skipping live OpenAI test",
)
async def test_openai_models_list():
    """Test OpenAI: GET /v1/models."""
    client = AsyncOpenAI(api_key=os.environ["OPENAI_API_KEY"])
    
    try:
        models = await client.models.list()
        assert len(models.data) > 0
        print("OK: GET /v1/models")
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        raise
    finally:
        await client.close()


@pytest.mark.live
@pytest.mark.skipif(
    not os.getenv("OPENAI_API_KEY"),
    reason="OPENAI_API_KEY not set - skipping live OpenAI test",
)
async def test_openai_chat_completion():
    """Test OpenAI: 1 chat completion with max_tokens=5."""
    client = AsyncOpenAI(api_key=os.environ["OPENAI_API_KEY"])
    
    try:
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": "Say 'ok' only"}],
            max_tokens=5,
            temperature=0,
        )
        assert response.choices[0].message.content is not None
        print("OK: Chat completion (max_tokens=5)")
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        raise
    finally:
        await client.close()