"""Live test for Groq API."""

import os
import pytest
from groq import AsyncGroq


@pytest.mark.live
@pytest.mark.skipif(
    not os.getenv("GROQ_API_KEY"),
    reason="GROQ_API_KEY not set - skipping live Groq test",
)
async def test_groq_models_list():
    """Test Groq: GET /openai/v1/models."""
    client = AsyncGroq(api_key=os.environ["GROQ_API_KEY"])
    
    try:
        models = await client.models.list()
        assert len(models.data) > 0
        print("OK: GET /openai/v1/models")
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        raise
    finally:
        await client.close()


@pytest.mark.live
@pytest.mark.skipif(
    not os.getenv("GROQ_API_KEY"),
    reason="GROQ_API_KEY not set - skipping live Groq test",
)
async def test_groq_chat_completion():
    """Test Groq: 1 chat completion with max_tokens=5."""
    client = AsyncGroq(api_key=os.environ["GROQ_API_KEY"])
    
    try:
        response = await client.chat.completions.create(
            model="llama-3.1-8b-instant",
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