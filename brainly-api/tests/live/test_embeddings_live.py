"""Live test for sentence-transformers embeddings."""

import os
import pytest


@pytest.mark.live
async def test_local_embeddings():
    """Test local embeddings: Embed 'test' → 384-dim vector."""
    try:
        from sentence_transformers import SentenceTransformer
        
        model_name = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
        model = SentenceTransformer(model_name)
        
        embedding = model.encode("test")
        
        assert len(embedding) == 384
        assert all(isinstance(x, float) for x in embedding)
        print("OK: Embed 'test' → 384-dim vector")
        
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        raise