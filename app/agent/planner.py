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
    check_travel_safety_and_storm_advisory,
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

    def _extract_destination(self, message: str) -> str:
        """Extracts target travel destination from user query text.

        Args:
            message: User query text.

        Returns:
            Resolved destination name string.
        """
        msg_lower = message.lower()
        if "tahoe" in msg_lower:
            return "Lake Tahoe"
        if "napa" in msg_lower:
            return "Napa Valley"
        if "carmel" in msg_lower:
            return "Carmel-by-the-Sea"
        if "sonoma" in msg_lower:
            return "Sonoma County"
        if "yosemite" in msg_lower:
            return "Yosemite National Park"

        # Regex fallback for patterns like "to <Destination>" or "in <Destination>"
        match = re.search(
            r"(?:to|in|for|visit|exploring)\s+([A-Z][a-zA-Z\s]+?)(?:\s+(?:for|in|under|with|\$|\.|\!|\?|$))",
            message,
        )
        if match:
            candidate = match.group(1).strip()
            ignored = {"a vacation", "a trip", "a getaway", "2", "two", "one night", "weekend"}
            if candidate.lower() not in ignored:
                return candidate.title()

        return "Napa Valley"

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
        self,
        lodging_options: list[dict[str, Any]],
        nights: int,
        budget_max: float | None,
        prefer_bnb: bool = False,
    ) -> tuple[dict[str, Any], dict[str, float]]:
        """Selects accommodation and calculates itemized expenses matching constraints.

        Args:
            lodging_options: Available hotels.
            nights: Number of nights.
            budget_max: Optional maximum budget limit.
            prefer_bnb: Whether user specifically requested B&B or intimate inn.

        Returns:
            Tuple of (selected_lodging_dict, calculated_budget_summary_dict).
        """
        # Case A: Budget constrained (e.g. Under $1,000 for weekend or under $600 for 1 night)
        if budget_max:
            affordable = sorted(
                [h for h in lodging_options if h["nightly_rate_usd"] * nights <= budget_max * 0.65],
                key=lambda x: x["nightly_rate_usd"],
            )
            selected = affordable[0] if affordable else lodging_options[-1]
            lodging_cost = selected["nightly_rate_usd"] * nights
            dining_cost = 130.0 if nights == 1 else 250.0
            act_cost = 40.0 if nights == 1 else 80.0
            transport = 40.0 if nights == 1 else 80.0
            summary = calculate_trip_total(lodging_cost, dining_cost, act_cost, transport)
            return selected, summary

        # Case B: Specific B&B preference requested
        if prefer_bnb:
            bnbs = [h for h in lodging_options if h.get("lodging_type") == "bnb" or "b&b" in h.get("vibe", "").lower()]
            if bnbs:
                selected = bnbs[0]
                lodging_cost = selected["nightly_rate_usd"] * nights
                dining_cost = 180.0 * nights
                act_cost = 240.0
                transport = 80.0 * nights
                summary = calculate_trip_total(lodging_cost, dining_cost, act_cost, transport)
                return selected, summary

        # Case C: Standard luxury romantic weekend
        selected = lodging_options[0]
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
            destination = self._extract_destination(user_message)

            # Check conversational preferences
            history_text = " ".join([m.get("content", "") for m in self.context_buffer]).lower()
            prefer_bnb = "b&b" in history_text or "bnb" in history_text or "b&b" in user_message.lower()
            prefer_music = (
                "music" in history_text
                or "show" in history_text
                or "music" in user_message.lower()
                or "show" in user_message.lower()
            )
            is_safety_query = any(
                k in user_message.lower()
                for k in ["weather", "storm", "safe to travel", "safety", "chains", "snow", "road condition"]
            )

            logger.info(
                f"Consultation params: user='{user_id}', destination='{destination}', nights={nights}, "
                f"budget_max={budget_max}, prefer_bnb={prefer_bnb}, prefer_music={prefer_music}, safety={is_safety_query}"
            )

            # 4. Tool orchestration
            with trace_span("tools.execution", attributes={"input.value": destination}, span_kind="TOOL") as tool_span:
                seasonality = check_seasonality(destination)
                lodging_options = search_romantic_lodging(destination)
                dining_and_acts = search_dining_and_activities(destination)
                selected_lodging, budget_summary = self._select_lodging_and_budget(
                    lodging_options, nights, budget_max, prefer_bnb=prefer_bnb
                )
                safety_report = check_travel_safety_and_storm_advisory(destination) if is_safety_query else None
                tool_span.set_attribute(
                    "output.value",
                    f"Selected {selected_lodging['name']} in {destination} for {nights} night(s). Total: ${budget_summary['grand_total_usd']:.2f}",
                )

            # 5. Build dynamic day-by-day itinerary
            itinerary = self._build_dynamic_itinerary(
                destination=destination,
                lodging=selected_lodging,
                dining=dining_and_acts.get("dining", []),
                activities=dining_and_acts.get("activities", []),
                budget=budget_summary,
                nights=nights,
                prefer_music=prefer_music,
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
                destination,
                seasonality,
                budget_summary,
                memory_facts,
                selected_lodging,
                nights,
                budget_max,
                safety_report=safety_report,
            )
            agent_span.set_attribute("output.value", final_reply[:500])

            response_payload = {
                "reply": final_reply,
                "itinerary": itinerary,
                "budget": budget_summary,
                "recalled_memories": memory_facts,
                "safety_advisory": safety_report,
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
        destination: str,
        seasonality: dict[str, Any],
        budget: dict[str, float],
        memories: list[str],
        lodging: dict[str, Any],
        nights: int,
        budget_max: float | None,
        safety_report: dict[str, Any] | None = None,
    ) -> str:
        """Synthesizes human-grade advisory response text."""
        if safety_report and not safety_report.get("is_safe_to_travel", True):
            alert = safety_report.get("alert_title", "Weather Advisory")
            status = safety_report.get("safety_status", "Travel Warning")
            cw = safety_report.get("current_weather", {})
            return (
                f"⚠️ **TRAVEL ADVISORY FOR {destination.upper()}:** {alert}\n\n"
                f"Current conditions report **{cw.get('conditions', 'Stormy')}** with temperatures around "
                f"**{cw.get('temperature_f', 32):.0f}°F** and wind gusts up to **{cw.get('wind_gusts_mph', 45):.0f} mph**.\n\n"
                f"🚨 **Safety Status:** **{status}**\n\n"
                f"• Mountain passes (I-80 Donner Summit & US-50 Echo Summit) currently require tire chains (R2 controls) with intermittent closures.\n"
                f"• **Recommendation:** Postpone travel across high Sierra passes until storm systems ease. Detailed pass reports and safety checklists are displayed on your canvas."
            )

        rec_date = seasonality.get("recommendation", "Spring or Fall")
        grand_total = budget.get("grand_total_usd", 2100.0)
        memory_note = f" (factoring in: {', '.join(memories)})" if memories else ""
        hotel_name = lodging.get("name", "Boutique Lodging")
        hotel_rate = lodging.get("nightly_rate_usd", 350.0)

        constraint_note = f" strictly within your ${budget_max:,.0f} limit" if budget_max else ""

        return (
            f"Here is your personalized {nights}-night romantic {destination} escape{constraint_note}{memory_note}!\n\n"
            f"📅 **Best Dates:** {rec_date}\n\n"
            f"🏡 **Where to Stay:** We recommend **{hotel_name}** (${hotel_rate:,.0f}/night)—"
            f"{lodging.get('vibe', 'romantic ambiance')}.\n\n"
            f"💰 **Total Estimated Cost for Two:** **${grand_total:,.2f}** "
            f"(including {nights} night stay, romantic dining, and transport).\n\n"
            f"Check out your tailored {nights + 1}-day itinerary and cost breakdown on the canvas!"
        )

    def _build_dynamic_itinerary(
        self,
        destination: str,
        lodging: dict[str, Any],
        dining: list[dict[str, Any]],
        activities: list[dict[str, Any]],
        budget: dict[str, float],
        nights: int,
        prefer_music: bool = False,
    ) -> dict[str, Any]:
        """Compiles tailored day-by-day plan matching duration, destination, and budget constraints."""
        hotel_name = lodging.get("name", "Boutique Lodging")

        d1 = dining[0]["name"] if len(dining) > 0 else f"Romantic dinner in {destination}"
        l1 = dining[1]["name"] if len(dining) > 1 else f"Scenic lunch in {destination}"
        d2 = dining[2]["name"] if len(dining) > 2 else f"Farewell dinner in {destination}"

        music_act = next(
            (a for a in activities if "music" in a.get("type", "").lower() or "show" in a.get("title", "").lower()),
            None,
        )
        a1 = activities[0]["title"] if len(activities) > 0 else f"Explore {destination}"
        a2 = activities[1]["title"] if len(activities) > 1 else "Panoramic highlights tour"
        a3 = (
            music_act["title"]
            if (prefer_music and music_act)
            else (activities[2]["title"] if len(activities) > 2 else "Local sights")
        )

        if nights == 1:
            return {
                "title": f"Romantic 1-Night {destination} Getaway (Under ${budget['grand_total_usd']:,.0f})",
                "destination": destination,
                "lodging_choice": lodging,
                "total_budget_usd": budget["grand_total_usd"],
                "days": [
                    {
                        "day": 1,
                        "title": f"Afternoon Arrival & Candlelit Evening in {destination}",
                        "events": [
                            f"2:30 PM: Check in to {hotel_name}. Settle in and enjoy the romantic ambiance.",
                            f"4:30 PM: Scenic exploration: {a1}.",
                            f"7:00 PM: Romantic dinner at {d1}.",
                            *(
                                [f"9:00 PM: Evening entertainment: {music_act['title']}."]
                                if (prefer_music and music_act)
                                else []
                            ),
                        ],
                    },
                    {
                        "day": 2,
                        "title": "Panoramic Morning & Scenic Departure",
                        "events": [
                            f"9:30 AM: Morning excursion: {a2}.",
                            f"12:00 PM: Relaxed artisan lunch at {l1} before departure.",
                        ],
                    },
                ],
            }

        return {
            "title": f"Romantic 3-Day {destination} Escape",
            "destination": destination,
            "lodging_choice": lodging,
            "total_budget_usd": budget["grand_total_usd"],
            "days": [
                {
                    "day": 1,
                    "title": f"Arrival, Welcome & Evening Dining in {destination}",
                    "events": [
                        f"3:00 PM: Check in to {hotel_name}. Unwind and settle in.",
                        f"5:30 PM: Golden hour exploration: {a1}.",
                        f"7:30 PM: Dinner at {d1}.",
                    ],
                },
                {
                    "day": 2,
                    "title": "Scenic Highlights, Nature & Evening Performance",
                    "events": [
                        f"9:30 AM: Morning excursion: {a2}.",
                        f"12:30 PM: Al fresco lunch at {l1}.",
                        f"3:00 PM: Signature experience: {a3}.",
                        f"7:30 PM: Romantic dinner at {d2}.",
                        *(
                            [f"9:30 PM: Live Music & Show: {music_act['title']} ({music_act.get('details', '')})."]
                            if (prefer_music and music_act)
                            else []
                        ),
                    ],
                },
                {
                    "day": 3,
                    "title": "Morning Sightseeing & Leisurely Departure",
                    "events": [
                        f"10:30 AM: Relaxed morning scenery and sights around {destination}.",
                        "1:00 PM: Farewell lunch before heading home refreshed.",
                    ],
                },
            ],
        }
