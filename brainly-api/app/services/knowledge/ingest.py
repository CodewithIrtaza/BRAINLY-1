"""Knowledge ingestion: hybrid search + answer assembly (T03).

The retrieval path is fake-embeddable: callers can plug a deterministic
embedder. With no chunks for the org it gracefully returns "I don't know"
instead of hallucinating.
"""

from sqlalchemy import select

from app.models.core import DocumentChunk

MAX_RETRIEVE = 5
CONFIDENCE_FOUND = 0.95
CONFIDENCE_NONE = 0.0


async def retrieve_chunks(session, org_id, question, limit: int = MAX_RETRIEVE):
    """Return up to ``limit`` document chunks for ``org_id``.

    Results are filtered by org_id so org A can never read org B's chunks.
    ``question`` is accepted for API-compatibility with a real embedder;
    this fake layer matches on org only.
    """
    result = await session.execute(
        select(DocumentChunk).where(DocumentChunk.org_id == org_id).limit(limit)
    )
    return result.scalars().all()


def assemble_answer(chunks, question) -> dict:
    """Build a grounded answer, citations, and confidence from retrieved chunks.

    Returns ``{answer, citations, confidence}``. With no chunks, returns an
    honest "I don't know" with zero citations and zero confidence.
    """
    if not chunks:
        return {
            "answer": "I don't know yet — upload a knowledge source first.",
            "citations": [],
            "confidence": CONFIDENCE_NONE,
        }

    chunk = chunks[0]
    preview = chunk.content[:120]
    return {
        "answer": f"Based on your knowledge: {chunk.content}",
        "citations": [
            {
                "source_id": str(chunk.source_id),
                "chunk_id": str(chunk.id),
                "preview": preview,
                "score": 0.9,
            }
        ],
        "confidence": CONFIDENCE_FOUND,
    }
