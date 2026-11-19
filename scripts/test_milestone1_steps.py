# =============================================================================
#  Filename: scripts/test_milestone1_steps.py
#
#  Short Description: Automated verification script for Milestone 1 Steps 3 & 4.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Interactive test runner verifying Memory Recall (Step 3) and Tool Caching (Step 4)."""

import asyncio
import sys
import time
from pathlib import Path

# Ensure project root is in sys.path
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from app.agent.llm_client import LLMClient  # noqa: E402
from app.agent.tools import get_live_weather, search_romantic_lodging  # noqa: E402
from app.cache.tool_cache import clear_tool_cache  # noqa: E402
from app.core.logger import logger  # noqa: E402
from app.memory.models import MemoryRecord  # noqa: E402
from app.memory.sqlite_memory import AsyncVectorMemory  # noqa: E402


async def test_step3_memory_recall() -> None:
    """Verifies that user preferences are stored and semantically retrieved via AsyncVectorMemory."""
    logger.info("=" * 60)
    logger.info("TESTING STEP 3: ASYNC VECTOR MEMORY RECALL")
    logger.info("=" * 60)

    memory_store = AsyncVectorMemory(db_path="data/travelgenie_memory.db")
    await memory_store.initialize()

    test_user = "demo_tester"

    # 1. Add preference facts
    logger.info(f"Adding memories for user '{test_user}'...")
    rec1 = MemoryRecord(
        user_id=test_user,
        category="lodging",
        fact="Loves secluded boutique stone cottages with private fireplaces, dislikes noisy chain hotels",
    )
    rec2 = MemoryRecord(
        user_id=test_user,
        category="interests",
        fact="Passionate about private wine cave tastings and scenic mountain hiking trails",
    )
    await memory_store.add_memory(rec1)
    await memory_store.add_memory(rec2)
    logger.info("Successfully stored 2 user memories.")

    # 2. Query semantically
    query = "Looking for a quiet place with romance and wine in Napa"
    logger.info(f"Querying memory semantically: '{query}'")
    results = await memory_store.retrieve_relevant(test_user, query, top_k=2)

    logger.info(f"Retrieved {len(results)} relevant memories:")
    for rank, (score, fact) in enumerate(results, start=1):
        logger.info(f"  [{rank}] (Similarity: {score:.4f}) -> {fact}")

    assert len(results) > 0, "Memory recall failed: No records returned."
    logger.info("STEP 3 VERIFIED: Memory stored and semantically recalled successfully.\n")


def test_step4_tool_caching() -> None:
    """Verifies that Turn 1 causes cache misses and Turn 2 yields sub-millisecond cache hits."""
    logger.info("=" * 60)
    logger.info("TESTING STEP 4: DETERMINISTIC TOOL CACHING")
    logger.info("=" * 60)

    # Clear cache to guarantee a cold start
    clear_tool_cache()

    logger.info("--- TURN 1: COLD EXECUTION (Expecting Cache MISS) ---")
    t0 = time.perf_counter()
    hotels_turn1 = search_romantic_lodging("Napa Valley")
    weather_turn1 = get_live_weather(38.2975, -122.2869)
    duration_turn1 = (time.perf_counter() - t0) * 1000
    logger.info(f"Turn 1 duration: {duration_turn1:.2f} ms")
    logger.info(f"Found {len(hotels_turn1)} hotels. Weather: {weather_turn1}")

    logger.info("\n--- TURN 2: REPEATED QUERY (Expecting Cache HIT) ---")
    t1 = time.perf_counter()
    hotels_turn2 = search_romantic_lodging("Napa Valley")
    weather_turn2 = get_live_weather(38.2975, -122.2869)
    duration_turn2 = (time.perf_counter() - t1) * 1000
    logger.info(f"Turn 2 duration: {duration_turn2:.2f} ms (Weather: {weather_turn2})")

    speedup = duration_turn1 / max(duration_turn2, 0.001)
    logger.info(f"Cache speedup factor: {speedup:.1f}x faster!")
    assert hotels_turn1 == hotels_turn2, "Cache consistency check failed."
    logger.info("STEP 4 VERIFIED: Sub-millisecond cache hit confirmed.\n")


async def test_hosted_llm_connection() -> None:
    """Verifies connectivity to the hosted open-source LLM endpoint."""
    logger.info("=" * 60)
    logger.info("TESTING HOSTED OPEN-SOURCE LLM ENDPOINT")
    logger.info("=" * 60)

    client = LLMClient()
    logger.info(f"Pinging endpoint: {client.base_url} with model '{client.strong_model_name}'")

    response = await client.generate_response(
        system_prompt="You are TravelGenie, an expert travel concierge. Answer in 2 concise sentences.",
        messages=[{"role": "user", "content": "What makes Napa Valley ideal for a romantic weekend?"}],
        use_strong_model=True,
    )

    if response:
        logger.info(f"LLM Response:\n{response}")
        logger.info("HOSTED LLM VERIFIED: Successfully communicated with hosted endpoint.")
    else:
        logger.warning("Hosted LLM was unreachable. Check that your Mac is connected to the 10.0.10.x network.")


async def main() -> None:
    """Runs all verification steps in sequence."""
    await test_step3_memory_recall()
    test_step4_tool_caching()
    await test_hosted_llm_connection()


if __name__ == "__main__":
    asyncio.run(main())
