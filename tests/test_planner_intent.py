# =============================================================================
#  Filename: tests/test_planner_intent.py
#
#  Short Description: Unit tests verifying intent parsing and dynamic budget/duration plans.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Test suite verifying distinct itinerary and budget synthesis based on user constraints."""

import pytest

from app.agent.planner import TravelGeniePlanner
from app.memory.sqlite_memory import AsyncVectorMemory


@pytest.mark.asyncio
async def test_distinct_budget_and_duration_plans(temp_memory_store: AsyncVectorMemory) -> None:
    """Verifies that budget and duration constraints produce distinct itineraries and hotel selections."""
    planner = TravelGeniePlanner(memory_store=temp_memory_store)

    # Prompt 1: Unconstrained romantic weekend
    res_weekend = await planner.consult("test_user", "Plan a romantic getaway for 2 to Napa")
    itin_weekend = res_weekend["itinerary"]
    budget_weekend = res_weekend["budget"]

    # Prompt 2: Constrained 1-night under $600
    res_budget = await planner.consult("test_user", "plan a napa getaway for 2 in under $600 for one night.")
    itin_budget = res_budget["itinerary"]
    budget_budget = res_budget["budget"]

    # Verify duration differences
    assert len(itin_weekend["days"]) == 3
    assert len(itin_budget["days"]) == 2

    # Verify budget and lodging differences
    assert budget_weekend["grand_total_usd"] > 1500.0
    assert budget_budget["grand_total_usd"] <= 600.0
    assert itin_weekend["lodging_choice"]["name"] != itin_budget["lodging_choice"]["name"]
