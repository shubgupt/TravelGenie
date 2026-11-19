# =============================================================================
#  Filename: tests/test_cache.py
#
#  Short Description: Unit tests for deterministic cache key computation and cached tool behavior.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Cache layer verification tests."""

from app.cache.tool_cache import (
    cached_tool,
    clear_tool_cache,
    compute_cache_key,
)

_CALL_COUNT = 0


@cached_tool(ttl_seconds=300)
def _mock_expensive_tool(destination: str, guests: int) -> str:
    """Mock tool tracking invocation count."""
    global _CALL_COUNT
    _CALL_COUNT += 1
    return f"Plan for {destination} with {guests} guests (Call {_CALL_COUNT})"


def test_cache_key_determinism() -> None:
    """Verifies that identical parameters generate exact matching SHA-256 keys."""
    key1 = compute_cache_key("test_tool", ("Napa",), {"budget": 1000})
    key2 = compute_cache_key("test_tool", ("Napa",), {"budget": 1000})
    key3 = compute_cache_key("test_tool", ("Napa",), {"budget": 2000})

    assert key1 == key2
    assert key1 != key3


def test_cached_tool_execution() -> None:
    """Verifies that subsequent calls with identical arguments hit cache and avoid re-execution."""
    global _CALL_COUNT
    _CALL_COUNT = 0
    clear_tool_cache()

    # Turn 1: Cold call executes
    res1 = _mock_expensive_tool("Napa Valley", 2)
    assert _CALL_COUNT == 1
    assert "Call 1" in res1

    # Turn 2: Repeated call must hit cache without incrementing _CALL_COUNT
    res2 = _mock_expensive_tool("Napa Valley", 2)
    assert _CALL_COUNT == 1
    assert res2 == res1
