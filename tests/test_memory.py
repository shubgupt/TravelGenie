# =============================================================================
#  Filename: tests/test_memory.py
#
#  Short Description: Unit tests for async SQLite memory insertion and vector similarity retrieval.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Async vector memory verification tests."""

import pytest
from app.memory.models import MemoryRecord
from app.memory.sqlite_memory import AsyncVectorMemory


@pytest.mark.asyncio
async def test_memory_add_and_retrieve(temp_memory_store: AsyncVectorMemory) -> None:
    """Verifies that facts are vectorized, stored, and recalled based on semantic relevance."""
    user_id = "test_user_001"

    # Add memories with distinct semantic contexts
    await temp_memory_store.add_memory(
        MemoryRecord(
            user_id=user_id,
            category="dietary",
            fact="Strict pescatarian who loves wood-fired seafood and farm-to-table vegetables"
        )
    )
    await temp_memory_store.add_memory(
        MemoryRecord(
            user_id=user_id,
            category="lodging",
            fact="Prefers secluded boutique cottages with fireplaces rather than big chain resorts"
        )
    )

    # Query with semantic similarity to lodging
    results = await temp_memory_store.retrieve_relevant(
        user_id=user_id,
        query="Where should we stay for a romantic weekend?",
        top_k=1
    )

    assert len(results) == 1
    score, top_fact = results[0]
    assert score > 0.0
    assert "boutique cottages with fireplaces" in top_fact
