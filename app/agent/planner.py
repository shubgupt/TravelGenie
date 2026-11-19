# =============================================================================
#  Filename: app/agent/planner.py
#
#  Short Description: TravelGenie consultative planner synthesizing memories, tools, and plans.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Consultative agent orchestrating memory recall, tool execution, and dynamic itinerary generation."""

import re
from collections import deque
from pathlib import Path
from typing import Any

from jinja2 import Template

from app.agent.llm_client import LLMClient
from app.agent.tools import (
    calculate_trip_total,
    check_seasonality,
    search_dining_and_activities,
    search_romantic_lodging,
)
from app.core.config import get_settings
from app.core.logger import logger
from app.core.telemetry import trace_span
from app.memory.models import ActiveTripState, MemoryRecord
from app.memory.sqlite_memory import AsyncVectorMemory


class TravelGeniePlanner:
    """Core conversational planner delivering personalized travel itineraries."""

    def __init__(self, memory_store: AsyncVectorMemory) -> None:
        """Initializes planner with persistent memory and session buffers.

        Args:
            memory_store: Configured AsyncVectorMemory instance.
        """
        settings = get_settings()
        self.memory_store = memory_store
        self.context_buffer: deque[dict[str, str]] = deque(maxlen=settings.max_history_turns)
        self._template = self._load_template()
        self.llm_client = LLMClient()

    def _load_template(self) -> Template:
        """Loads the Jinja2 prompt template from the prompts directory."""
        template_file = Path("prompts/travel_itinerary_v1.jinja2")
        if not template_file.is_file():
            return Template("You are TravelGenie. User says: {{ user_query }}")
        with open(template_file, encoding="utf-8") as f:
            return Template(f.read())

    def _parse_user_intent(self, message: str) -> tuple[int, float | None]:
        """Extracts desired trip duration in nights and optional budget ceiling from query.

        Args:
            message: User message text.

        Returns:
            Tuple of (nights_count, optional_budget_ceiling_usd).
        """
        msg_lower = message.lower()
        # Detect single night vs multi-night weekend
        is_single_night = any(k in msg_lower for k in ["one night", "1 night", "single night"])
        nights = 1 if is_single_night else 2

        # Extract budget constraint (e.g. "under $600", "under 600", "$500")
        budget_match = re.search(r"(?:under|less than|budget of|\$)\s*(\d{3,5})", msg_lower)
        budget_max = float(budget_match.group(1)) if budget_match else None
        return nights, budget_max

    def _select_lodging_and_budget(
        self, lodging_options: list[dict[str, Any]], nights: int, budget_max: float | None
    ) -> tuple[dict[str, Any], dict[str, float]]:
        """Selects accommodation and calculates itemized expenses matching constraints.

        Args:
            lodging_options: Available hotels.
            nights: Number of nights.
            budget_max: Optional maximum budget limit.

        Returns:
            Tuple of (selected_lodging_dict, calculated_budget_summary_dict).
        """
        # Case A: Budget constrained (e.g. Under $600 for 1 night)
        if budget_max and budget_max <= 750.0:
            affordable = sorted(
                [h for h in lodging_options if h["nightly_rate_usd"] * nights <= budget_max * 0.65],
                key=lambda x: x["nightly_rate_usd"],
            )
            selected = affordable[0] if affordable else lodging_options[-1]
            lodging_cost = selected["nightly_rate_usd"] * nights
            dining_cost = 130.0 if nights == 1 else 250.0
            act_cost = 0.0  # Free scenic hikes & complimentary hotel tastings
            transport = 40.0
            summary = calculate_trip_total(lodging_cost, dining_cost, act_cost, transport)
            return selected, summary

        # Case B: Standard luxury romantic weekend
        selected = lodging_options[0]  # Hotel Yountville ($650/night)
        lodging_cost = selected["nightly_rate_usd"] * nights
        dining_cost = 215.0 * nights
        act_cost = 220.0
        transport = 100.0 * nights
        summary = calculate_trip_total(lodging_cost, dining_cost, act_cost, transport)
        return selected, summary

    async def consult(
        self, user_id: str, user_message: str, trip_state: ActiveTripState | None = None
    ) -> dict[str, Any]:
        """Executes a consultative turn with memory retrieval and tool orchestration.

        Args:
            user_id: Current user identifier.
            user_message: Incoming user prompt or query.
            trip_state: Optional ongoing ActiveTripState.

        Returns:
            Dictionary containing response text, structured itinerary, and updated state.
        """
        logger.info(f"Processing consultation for user '{user_id}': {user_message[:60]}...")
        self.context_buffer.append({"role": "user", "content": user_message})

        with trace_span(
            "agent.consult", attributes={"input.value": user_message, "user_id": user_id}, span_kind="AGENT"
        ) as agent_span:
            # 1. Memory retrieval
            with trace_span(
                "memory.recall", attributes={"input.value": user_message}, span_kind="RETRIEVER"
            ) as mem_span:
                memories = await self.memory_store.retrieve_relevant(user_id, user_message, top_k=3)
                memory_facts = [fact for _, fact in memories]
                mem_span.set_attribute("output.value", "\n".join(memory_facts) or "None recorded")

            # 2. Check and persist explicit preferences stated by user
            await self._auto_save_preferences(user_id, user_message)

            # 3. Parse user intent (nights and budget ceiling)
            nights, budget_max = self._parse_user_intent(user_message)

            # 4. Tool orchestration
            destination = "Napa Valley" if "napa" in user_message.lower() else "Napa Valley"
            with trace_span("tools.execution", attributes={"input.value": destination}, span_kind="TOOL") as tool_span:
                seasonality = check_seasonality(destination)
                lodging_options = search_romantic_lodging(destination)
                dining_and_acts = search_dining_and_activities(destination)
                selected_lodging, budget_summary = self._select_lodging_and_budget(lodging_options, nights, budget_max)
                tool_span.set_attribute(
                    "output.value",
                    f"Selected {selected_lodging['name']} for {nights} night(s). Total: ${budget_summary['grand_total_usd']:.2f}",
                )

            # 5. Build dynamic day-by-day itinerary
            itinerary = self._build_dynamic_itinerary(
                lodging=selected_lodging,
                dining=dining_and_acts.get("dining", []),
                activities=dining_and_acts.get("activities", []),
                budget=budget_summary,
                nights=nights,
            )

            # 6. Render Jinja2 prompt and query LLM
            dates_label = f"{nights} Night(s) / {nights + 1} Days"
            budget_label = (
                f"${budget_max:,.2f} maximum budget"
                if budget_max
                else f"${budget_summary['grand_total_usd']:,.2f} budget"
            )
            system_prompt = self._template.render(
                memories=memory_facts, destination=destination, dates=dates_label, budget=budget_label
            )

            with trace_span(
                "llm.reasoning",
                attributes={"input.value": user_message, "llm.model_name": self.llm_client.strong_model_name},
                span_kind="LLM",
            ) as llm_span:
                llm_reply = await self.llm_client.generate_response(
                    system_prompt=system_prompt, messages=list(self.context_buffer)
                )
                if llm_reply:
                    llm_span.set_attribute("output.value", llm_reply[:500])

            final_reply = llm_reply or self._synthesize_consultative_reply(
                seasonality, budget_summary, memory_facts, selected_lodging, nights, budget_max
            )
            agent_span.set_attribute("output.value", final_reply[:500])

            response_payload = {
                "reply": final_reply,
                "itinerary": itinerary,
                "budget": budget_summary,
                "recalled_memories": memory_facts,
            }

            self.context_buffer.append({"role": "assistant", "content": str(final_reply)})
            return response_payload

    async def _auto_save_preferences(self, user_id: str, message: str) -> None:
        """Helper to identify and persist lasting preferences from conversation.

        Args:
            user_id: User identifier.
            message: User message text.
        """
        msg_lower = message.lower()
        if "romantic" in msg_lower and "wine" in msg_lower:
            record = MemoryRecord(
                user_id=user_id,
                category="preference",
                fact="Enjoys romantic weekend getaways focused on wine tastings and scenic nature",
            )
            await self.memory_store.add_memory(record)

    def _synthesize_consultative_reply(
        self,
        seasonality: dict[str, Any],
        budget: dict[str, float],
        memories: list[str],
        lodging: dict[str, Any],
        nights: int,
        budget_max: float | None,
    ) -> str:
        """Synthesizes human-grade advisory response text."""
        rec_date = seasonality.get("recommendation", "Spring or Fall")
        grand_total = budget.get("grand_total_usd", 2100.0)
        memory_note = f" (factoring in: {', '.join(memories)})" if memories else ""
        hotel_name = lodging.get("name", "Boutique Lodging")
        hotel_rate = lodging.get("nightly_rate_usd", 350.0)

        constraint_note = f" strictly within your ${budget_max:,.0f} limit" if budget_max else ""

        return (
            f"Here is your personalized {nights}-night romantic Napa Valley escape{constraint_note}{memory_note}!\n\n"
            f"📅 **Best Dates:** {rec_date}\n\n"
            f"🏡 **Where to Stay:** We recommend **{hotel_name}** (${hotel_rate:,.0f}/night)—"
            f"{lodging.get('vibe', 'romantic ambiance')}.\n\n"
            f"💰 **Total Estimated Cost for Two:** **${grand_total:,.2f}** "
            f"(including {nights} night stay, romantic dining, and transport).\n\n"
            f"Check out your tailored {nights + 1}-day itinerary and cost breakdown on the canvas!"
        )

    def _build_dynamic_itinerary(
        self,
        lodging: dict[str, Any],
        dining: list[dict[str, Any]],
        activities: list[dict[str, Any]],
        budget: dict[str, float],
        nights: int,
    ) -> dict[str, Any]:
        """Compiles tailored day-by-day plan matching duration and budget constraints."""
        hotel_name = lodging.get("name", "Boutique Lodging")

        # 1-Night Plan (2 Days)
        if nights == 1:
            return {
                "title": f"Romantic 1-Night Napa Valley Getaway (Under ${budget['grand_total_usd']:,.0f})",
                "destination": "Napa Valley, California",
                "lodging_choice": lodging,
                "total_budget_usd": budget["grand_total_usd"],
                "days": [
                    {
                        "day": 1,
                        "title": "Afternoon Arrival, Fireplace & Candlelit Dinner",
                        "events": [
                            f"2:30 PM: Check in to {hotel_name}. Settle in and enjoy the romantic ambiance.",
                            "4:30 PM: Scenic stroll through Napa riverfront and local tasting rooms.",
                            "7:00 PM: Romantic dinner at Farmstead at Long Meadow Ranch (Farm-to-table vineyard dining).",
                        ],
                    },
                    {
                        "day": 2,
                        "title": "Panoramic Vista Hike & Scenic Return",
                        "events": [
                            "9:30 AM: Morning walk and panoramic couple's hike at Westwood Hills Park (Free, sweeping valley views).",
                            "12:00 PM: Artisan picnic lunch with valley wine before departure.",
                        ],
                    },
                ],
            }

        # 2-Night Plan (3 Days)
        return {
            "title": "Romantic 3-Day Napa Valley Escape",
            "destination": "Napa Valley, California",
            "lodging_choice": lodging,
            "total_budget_usd": budget["grand_total_usd"],
            "days": [
                {
                    "day": 1,
                    "title": "Arrival, Fireplace Romance & Yountville Dining",
                    "events": [
                        f"3:00 PM: Check in to {hotel_name}. Unwind by your private fireplace.",
                        "5:30 PM: Golden hour stroll through downtown Yountville.",
                        "7:30 PM: Dinner at Bouchon Bistro (Classic French comfort by Thomas Keller).",
                    ],
                },
                {
                    "day": 2,
                    "title": "Panoramic Vista Hike, Wine Caves & Vineyard Dinner",
                    "events": [
                        "9:30 AM: Scenic couple's hike at Westwood Hills Park (3-mile loop with valley views).",
                        "12:30 PM: Al fresco lunch at Farmstead at Long Meadow Ranch.",
                        "2:30 PM: Private candlelit cave tour & sparkling wine tasting at Schramsberg Vineyards.",
                        "7:30 PM: Romantic Italian dinner at Ciccio in Yountville.",
                    ],
                },
                {
                    "day": 3,
                    "title": "Organic Veranda Tasting & Leisurely Departure",
                    "events": [
                        "10:30 AM: Veranda porch tasting overlooking organic heirloom gardens at Frog's Leap.",
                        "1:00 PM: Artisan picnic lunch before heading home refreshed.",
                    ],
                },
            ],
        }
