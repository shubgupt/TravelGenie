# =============================================================================
#  Filename: tests/harness/test_spec_regression.py
#
#  Short Description: Spec-driven regression test harness validating scenarios against JUnit.
#
#  Creation date: 2026-11-19
#  Author: Shubhagam.Gupta
# =============================================================================

"""Spec-driven test harness executing declarative YAML scenarios and asserting domain invariants."""

from pathlib import Path
from typing import Any

import pytest
import yaml

from app.agent.planner import TravelGeniePlanner
from app.core.logger import logger
from app.memory.sqlite_memory import AsyncVectorMemory


def load_scenarios() -> list[dict[str, Any]]:
    """Loads all test cases from the executable specification file.

    Returns:
        List of scenario dictionaries.
    """
    spec_path = Path("specs/scenarios_v1.yaml")
    if not spec_path.is_file():
        return []
    with open(spec_path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data.get("scenarios", [])


_SCENARIOS = load_scenarios()


@pytest.mark.asyncio
@pytest.mark.parametrize("scenario", _SCENARIOS, ids=lambda s: s["id"])
async def test_scenario_specification_compliance(
    scenario: dict[str, Any],
    temp_memory_store: AsyncVectorMemory,
) -> None:
    """Verifies that the agent satisfies all constraints and invariants specified in scenarios_v1.yaml.

    Args:
        scenario: Declarative scenario dictionary from spec.
        temp_memory_store: Isolated SQLite memory store fixture.
    """
    planner = TravelGeniePlanner(memory_store=temp_memory_store)
    query = scenario["input_query"]
    expected_c = scenario["expected_constraints"]
    invariants = scenario["expected_invariants"]

    logger.info(f"Executing Spec Harness: [{scenario['id']}] {scenario['name']}")

    result = await planner.consult(user_id="harness_user", user_message=query)
    itin = result["itinerary"]
    budget = result["budget"]

    # 1. Assert Days Count invariant
    assert len(itin["days"]) == expected_c["days_count"], (
        f"[{scenario['id']}] Expected {expected_c['days_count']} days, got {len(itin['days'])}"
    )

    # 2. Assert Budget Maximum ceiling invariant (if specified)
    if expected_c.get("max_budget_usd") is not None:
        assert budget["grand_total_usd"] <= expected_c["max_budget_usd"], (
            f"[{scenario['id']}] Budget violation: {budget['grand_total_usd']} > {expected_c['max_budget_usd']}"
        )

    # 3. Assert Minimum Budget floor invariant (if specified)
    if invariants.get("min_budget_usd") is not None:
        assert budget["grand_total_usd"] >= invariants["min_budget_usd"], (
            f"[{scenario['id']}] Luxury floor violation: {budget['grand_total_usd']} < {invariants['min_budget_usd']}"
        )

    # 4. Assert Expected Lodging invariant (if specified)
    if invariants.get("expected_hotel") is not None:
        hotel_name = itin["lodging_choice"]["name"]
        assert invariants["expected_hotel"] in hotel_name, (
            f"[{scenario['id']}] Expected hotel '{invariants['expected_hotel']}', got '{hotel_name}'"
        )

    # 5. Assert Destination invariant (if specified)
    if invariants.get("destination") is not None:
        assert invariants["destination"].lower() in itin["destination"].lower(), (
            f"[{scenario['id']}] Expected destination '{invariants['destination']}', got '{itin['destination']}'"
        )

    # 6. Assert Required Activity invariant (if specified)
    if invariants.get("required_activity") is not None:
        all_activities = " ".join([event for day in itin["days"] for event in day["events"]])
        assert invariants["required_activity"].lower() in all_activities.lower(), (
            f"[{scenario['id']}] Expected activity '{invariants['required_activity']}' not found in itinerary days"
        )

    # 7. Assert Safety Advisory Active invariant (if specified)
    if invariants.get("safety_advisory_active"):
        assert result.get("safety_advisory") is not None, (
            f"[{scenario['id']}] Expected safety advisory payload in result, got None"
        )

    # 8. Assert Transit Mode Flight invariant (if specified)
    if invariants.get("transit_mode_flight"):
        transit = itin.get("transit_logistics")
        assert transit is not None and transit.get("mode") == "flight", (
            f"[{scenario['id']}] Expected transit mode 'flight', got {transit}"
        )
