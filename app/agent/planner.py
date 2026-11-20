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
    calculate_transit_logistics,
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
        prefer_secluded: bool = False,
        prefer_walkable: bool = False,
        prefer_cheaper: bool = False,
    ) -> tuple[dict[str, Any], dict[str, float]]:
        """Selects accommodation and calculates itemized expenses matching constraints.

        Args:
            lodging_options: Available hotels.
            nights: Number of nights.
            budget_max: Optional maximum budget limit.
            prefer_bnb: Whether user specifically requested B&B or intimate inn.
            prefer_secluded: Whether user requested secluded / nature setting.
            prefer_walkable: Whether user requested central / downtown walkable setting.
            prefer_cheaper: Whether user requested the least expensive / budget stay option.

        Returns:
            Tuple of (selected_lodging_dict, calculated_budget_summary_dict).
        """
        # Filter out properties undergoing active noisy renovation unless explicitly chosen
        valid_options = [h for h in lodging_options if not h.get("renovation_advisory")]
        if not valid_options:
            valid_options = lodging_options

        if prefer_cheaper:
            valid_options = sorted(valid_options, key=lambda x: x.get("nightly_rate_usd", 9999))

        # Case A: Budget constrained (e.g. Under $1,000 for weekend or under $600 for 1 night)
        if budget_max:
            affordable = sorted(
                [h for h in valid_options if h["nightly_rate_usd"] * nights <= budget_max * 0.65],
                key=lambda x: x["nightly_rate_usd"],
            )
            selected = affordable[0] if affordable else valid_options[-1]
            lodging_cost = selected["nightly_rate_usd"] * nights
            dining_cost = 130.0 if nights == 1 else 250.0
            act_cost = 40.0 if nights == 1 else 80.0
            transport = 40.0 if nights == 1 else 80.0
            summary = calculate_trip_total(lodging_cost, dining_cost, act_cost, transport)
            return selected, summary

        # Case B: Secluded nature retreat requested
        if prefer_secluded:
            secluded_picks = [
                h
                for h in valid_options
                if "secluded" in h.get("setting", "").lower() or "secluded" in h.get("vibe", "").lower()
            ]
            if prefer_cheaper:
                secluded_picks = sorted(secluded_picks, key=lambda x: x.get("nightly_rate_usd", 9999))
            if secluded_picks:
                selected = secluded_picks[0]
                lodging_cost = selected["nightly_rate_usd"] * nights
                dining_cost = 220.0 * nights
                act_cost = 200.0
                transport = 90.0 * nights
                summary = calculate_trip_total(lodging_cost, dining_cost, act_cost, transport)
                return selected, summary

        # Case C: Specific B&B preference requested
        if prefer_bnb:
            bnbs = [h for h in valid_options if h.get("lodging_type") == "bnb" or "b&b" in h.get("vibe", "").lower()]
            if prefer_cheaper:
                bnbs = sorted(bnbs, key=lambda x: x.get("nightly_rate_usd", 9999))
            if bnbs:
                selected = bnbs[0]
                lodging_cost = selected["nightly_rate_usd"] * nights
                dining_cost = 180.0 * nights
                act_cost = 240.0
                transport = 80.0 * nights
                summary = calculate_trip_total(lodging_cost, dining_cost, act_cost, transport)
                return selected, summary

        # Case D: Downtown walkable requested
        if prefer_walkable:
            walkable_picks = [
                h
                for h in valid_options
                if "walkable" in h.get("setting", "").lower() or "walking" in h.get("distance_to_dining", "").lower()
            ]
            if prefer_cheaper:
                walkable_picks = sorted(walkable_picks, key=lambda x: x.get("nightly_rate_usd", 9999))
            if walkable_picks:
                selected = walkable_picks[0]
                lodging_cost = selected["nightly_rate_usd"] * nights
                dining_cost = 200.0 * nights
                act_cost = 200.0
                transport = 60.0 * nights
                summary = calculate_trip_total(lodging_cost, dining_cost, act_cost, transport)
                return selected, summary

        # Case E: Standard romantic escape
        selected = valid_options[0]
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
                raw_facts = [fact for _, fact in memories]
                # Deduplicate memory facts to prevent repetitive parentheticals
                memory_facts: list[str] = []
                for f in raw_facts:
                    if f not in memory_facts:
                        memory_facts.append(f)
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
            prefer_secluded = any(
                k in user_message.lower() or k in history_text for k in ["secluded", "quiet", "retreat", "nature lodge"]
            )
            prefer_walkable = any(
                k in user_message.lower() or k in history_text
                for k in ["walkable", "close to attractions", "in town", "downtown"]
            )
            is_flying = any(
                k in user_message.lower() or k in history_text
                for k in ["fly", "flight", "flying", "airport", "rental car", "plane"]
            )
            transit_mode = "flight" if is_flying else "drive"

            is_safety_query = any(
                k in user_message.lower()
                for k in ["weather", "storm", "safe to travel", "safety", "chains", "snow", "road condition"]
            )

            logger.info(
                f"Consultation params: user='{user_id}', destination='{destination}', nights={nights}, "
                f"budget_max={budget_max}, prefer_bnb={prefer_bnb}, prefer_music={prefer_music}, "
                f"secluded={prefer_secluded}, walkable={prefer_walkable}, mode={transit_mode}, safety={is_safety_query}"
            )

            prefer_cheaper = any(
                k in user_message.lower()
                for k in [
                    "less expensive",
                    "cheaper",
                    "cheapest",
                    "lower price",
                    "inexpensive",
                    "budget friendly",
                    "economical",
                ]
            )

            # 4. Tool orchestration
            with trace_span("tools.execution", attributes={"input.value": destination}, span_kind="TOOL") as tool_span:
                seasonality = check_seasonality(destination)
                lodging_options = search_romantic_lodging(destination)
                dining_and_acts = search_dining_and_activities(destination)
                selected_lodging, budget_summary = self._select_lodging_and_budget(
                    lodging_options,
                    nights,
                    budget_max,
                    prefer_bnb=prefer_bnb,
                    prefer_secluded=prefer_secluded,
                    prefer_walkable=prefer_walkable,
                    prefer_cheaper=prefer_cheaper,
                )
                safety_report = check_travel_safety_and_storm_advisory(destination) if is_safety_query else None
                transit_info = calculate_transit_logistics(destination, mode=transit_mode)
                tool_span.set_attribute(
                    "output.value",
                    f"Selected {selected_lodging['name']} in {destination} for {nights} night(s). Total: ${budget_summary['grand_total_usd']:.2f}",
                )

            # Check if user is explicitly confirming the proposed itinerary
            is_confirmation = any(
                k in user_message.lower()
                for k in [
                    "confirm this itinerary",
                    "confirm itinerary",
                    "confirm the itinerary",
                    "confirm this plan",
                    "confirm plan",
                    "confirm the plan",
                    "confirm this trip",
                    "confirm trip",
                    "lock it in",
                    "book it",
                    "book this",
                ]
            ) or (
                user_message.strip().lower()
                in ["confirm", "confirm it", "confirm this", "yes confirm", "please confirm"]
            )

            # Check if user is asking whether trip history is logged
            is_history_query = any(
                k in user_message.lower()
                for k in [
                    "trip history",
                    "history logged",
                    "is history logged",
                    "saved trips",
                    "log trips",
                    "are trips saved",
                    "is trip history logged",
                    "view past trips",
                    "previous trips",
                ]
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
                budget_constrained=bool(budget_max),
                transit_info=transit_info,
            )

            if is_history_query:
                saved_trips = await self.memory_store.get_trip_history(user_id)
                count = len(saved_trips)
                trips_summary = ""
                if count > 0:
                    trips_summary = "\n".join(
                        [
                            f"• **{t.get('itinerary', {}).get('title', 'Escape')}** ({t.get('itinerary', {}).get('destination', 'California')}) — "
                            f"${t.get('budget', {}).get('grand_total_usd', 0):,.2f} [{'✓ Confirmed & Booked' if t.get('is_confirmed') else 'Proposed Plan'}]"
                            for t in saved_trips[:5]
                        ]
                    )
                else:
                    trips_summary = "• Current active consultation is being automatically logged right now."

                history_text = (
                    "**Yes, your trip history is automatically and permanently logged in SQLite!**\n\n"
                    "Every vacation plan we design is recorded in our persistent trip archive and retained across your sessions.\n\n"
                    f"📂 **Logged Itineraries in Your Vault ({count}):**\n{trips_summary}\n\n"
                    "💡 **How to access:** Click the **Trip History** button in the top navigation bar at any time to review, "
                    "compare, or restore any previous itinerary directly onto your live canvas!"
                )
                return {
                    "response": history_text,
                    "itinerary": itinerary,
                    "budget": budget_summary,
                    "safety_advisory": safety_report,
                    "lodging_options": lodging_options,
                    "dining_picks": dining_and_acts.get("dining", []),
                    "activities_picks": dining_and_acts.get("activities", []),
                    "is_confirmed": False,
                }

            if is_confirmation:
                conf_text = (
                    f"🎉 **Your {destination} Escape is Officially Confirmed & Locked In!**\n\n"
                    f"• **Featured Stay:** **{selected_lodging['name']}** (${selected_lodging['nightly_rate_usd']:,.0f}/night)\n"
                    f"• **Destination:** {destination}\n"
                    f"• **Itemized Total:** **${budget_summary['grand_total_usd']:,.2f}**\n\n"
                    f"Your full itinerary has been confirmed and stored in your vault. All selected stays, dining, and transit buffers are finalized. "
                    f"You can now export your complete itinerary and safety pass via WhatsApp or Email on your canvas."
                )
                response_payload = {
                    "response": conf_text,
                    "itinerary": itinerary,
                    "budget": budget_summary,
                    "safety_advisory": safety_report,
                    "lodging_options": lodging_options,
                    "dining_picks": dining_and_acts.get("dining", []),
                    "activities_picks": dining_and_acts.get("activities", []),
                    "is_confirmed": True,
                }
                # Record confirmed trip in memory
                await self.memory_store.add_memory(
                    MemoryRecord(
                        user_id=user_id,
                        category="confirmed_trip",
                        fact=f"Confirmed and finalized a {nights}-night vacation to {destination} staying at {selected_lodging['name']}",
                    )
                )
                self.context_buffer.append({"role": "assistant", "content": conf_text})
                return response_payload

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
                renovation_warning=selected_lodging.get("renovation_advisory"),
            )
            agent_span.set_attribute("output.value", final_reply[:500])

            response_payload = {
                "reply": final_reply,
                "itinerary": itinerary,
                "budget": budget_summary,
                "recalled_memories": memory_facts,
                "safety_advisory": safety_report,
                "lodging_options": lodging_options[:5],
                "dining_picks": dining_and_acts.get("dining", []),
                "activities_picks": dining_and_acts.get("activities", []),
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
            existing = await self.memory_store.retrieve_relevant(user_id, "romantic wine getaway", top_k=1)
            if not existing:
                record = MemoryRecord(
                    user_id=user_id,
                    category="preference",
                    fact="Enjoys romantic weekend getaways focused on wine tastings and scenic nature",
                )
                await self.memory_store.add_memory(record)

    async def infer_preference_from_choice(self, user_id: str, choice_type: str, item: dict[str, Any]) -> None:
        """Loosely infers and persists user travel preferences based on selections made on canvas.

        Args:
            user_id: User identifier.
            choice_type: Type of selection ('lodging' or 'dining').
            item: The selected entity dictionary.
        """
        fact = None
        if choice_type == "lodging":
            rate = float(item.get("nightly_rate_usd", 0))
            setting = str(item.get("setting", "")).lower()
            name = str(item.get("name", "")).lower()
            if rate >= 500:
                fact = "Prefers luxury 5-star accommodations ($500+/night)"
            elif rate <= 250:
                fact = "Prefers high-value, cost-effective lodging ($250/night or less)"
            elif "secluded" in setting or "retreat" in setting:
                fact = "Prefers secluded, tranquil natural lodging over busy town centers"
            elif "walkable" in setting or "downtown" in setting:
                fact = "Prefers walkable town center lodging close to bistros and shops"
            elif "inn" in name or "b&b" in name:
                fact = "Appreciates intimate bed & breakfast hospitality"
        elif choice_type == "dining":
            cuisine = item.get("cuisine")
            is_budget = item.get("is_budget_gem", False)
            if cuisine:
                fact = f"Enjoys {cuisine} cuisine and culinary experiences"
            elif is_budget:
                fact = "Appreciates delicious budget-friendly local culinary gems"
        elif choice_type == "activity":
            act_type = str(item.get("type", "")).lower()
            title = str(item.get("title", "")).lower()
            if "wine" in act_type or "wine" in title:
                fact = "Enjoys private wine tastings and winery cave tours"
            elif "hik" in act_type or "hik" in title or "trail" in title or "nature" in title:
                fact = "Enjoys scenic nature hikes, parks, and outdoor excursions"
            elif "music" in act_type or "show" in title or "live" in title:
                fact = "Enjoys evening live music, performances, and intimate shows"
            elif "lake" in title or "boat" in title or "cruise" in title:
                fact = "Loves scenic lake cruises, waterside views, and alpine boating"
            else:
                fact = f"Interested in {item.get('title', 'outdoor activities')}"

        if fact:
            existing = await self.memory_store.retrieve_relevant(user_id, fact, top_k=1)
            if not existing:
                await self.memory_store.add_memory(MemoryRecord(user_id=user_id, category="preference", fact=fact))
                logger.info(f"Loosely inferred preference for '{user_id}': {fact}")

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
        renovation_warning: str | None = None,
    ) -> str:
        """Synthesizes human-grade advisory response text."""
        if safety_report and not safety_report.get("is_safe_to_travel", True):
            alert = safety_report.get("alert_title", "Weather Advisory")
            status = safety_report.get("safety_status", "Travel Warning")
            cw = safety_report.get("current_weather", {})
            return (
                f"**⚠️ Live Travel Hazard Advisory: {destination.upper()}**\n\n"
                f"**Alert:** {alert}\n\n"
                f"• **Current Conditions:** {cw.get('conditions', 'Stormy')} ({cw.get('temperature_f', 32):.0f}°F, gusts {cw.get('wind_gusts_mph', 45):.0f} mph)\n"
                f"• **Safety Status:** **{status}**\n"
                f"• **Mountain Passes:** I-80 Donner Summit & US-50 Echo Summit currently require tire chains (R2 controls) with intermittent closures.\n"
                f"• **Recommendation:** Postpone travel across high Sierra passes until storm systems ease. Detailed pass reports and safety checklists are displayed on your canvas."
            )

        rec_date = seasonality.get("recommendation", "Spring or Fall")
        grand_total = budget.get("grand_total_usd", 2100.0)
        memory_note = f"✨ *Tailored to your preference for {memories[0]}*\n\n" if memories else ""
        hotel_name = lodging.get("name", "Boutique Lodging")
        hotel_rate = lodging.get("nightly_rate_usd", 350.0)

        constraint_note = f" *(strictly under your ${budget_max:,.0f} limit)*" if budget_max else ""
        advisory_note = f"\n\n> ⚠️ **Property Notice:** {renovation_warning}" if renovation_warning else ""

        return (
            f"**Curated {nights}-Night Romantic {destination} Escape**{constraint_note}\n\n"
            f"{memory_note}"
            f"**📅 Prime Travel Window**\n"
            f"{rec_date}\n\n"
            f"**🏡 Recommended Stay**\n"
            f"**{hotel_name}** (${hotel_rate:,.0f}/night) — {lodging.get('vibe', 'romantic ambiance')}\n\n"
            f"**💰 Estimated Total for Two**\n"
            f"**${grand_total:,.2f}** (covering lodging, dining, activities, and transport)\n\n"
            f"{advisory_note}\n\n"
            f"Explore your interactive lodging carousel, curated dining, activities, and daily schedule on the right canvas."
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
        budget_constrained: bool = False,
        transit_info: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Compiles tailored day-by-day plan with smart budget balancing and transit logistics."""
        hotel_name = lodging.get("name", "Boutique Lodging")

        # Smart budget balancing: if budget constrained, pair first dining with high-value local culinary gems
        budget_gems = [d for d in dining if d.get("is_budget_gem")]
        regular_dining = [d for d in dining if not d.get("is_budget_gem")]

        if budget_constrained and budget_gems:
            d1_obj = regular_dining[0] if regular_dining else dining[0]
            l1_obj = budget_gems[0]
            d2_obj = (
                budget_gems[1]
                if len(budget_gems) > 1
                else (regular_dining[1] if len(regular_dining) > 1 else dining[0])
            )
        else:
            d1_obj = (
                dining[0]
                if dining
                else {"name": f"Romantic dinner in {destination}", "price_rating": "$$$", "cuisine": "Fine Dining"}
            )
            l1_obj = (
                dining[1]
                if len(dining) > 1
                else {"name": f"Scenic lunch in {destination}", "price_rating": "$$", "cuisine": "Artisan Café"}
            )
            d2_obj = (
                dining[2]
                if len(dining) > 2
                else {"name": f"Farewell dinner in {destination}", "price_rating": "$$$", "cuisine": "Regional Cuisine"}
            )

        d1 = f"{d1_obj['name']} ({d1_obj.get('price_rating', '$$$')} • {d1_obj.get('cuisine', '')})"
        l1 = f"{l1_obj['name']} ({l1_obj.get('price_rating', '$')} • {l1_obj.get('cuisine', '')})"
        d2 = f"{d2_obj['name']} ({d2_obj.get('price_rating', '$$')} • {d2_obj.get('cuisine', '')})"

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

        departure_transit_event = (
            transit_info.get("itinerary_event")
            if transit_info
            else f"🚗 Leisurely departure and return drive from {destination}."
        )

        if nights == 1:
            return {
                "title": f"Romantic 1-Night {destination} Getaway (Under ${budget['grand_total_usd']:,.0f})",
                "destination": destination,
                "lodging_choice": lodging,
                "total_budget_usd": budget["grand_total_usd"],
                "transit_logistics": transit_info,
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
                        "title": "Panoramic Morning, Culinary Gem & Departure Logistics",
                        "events": [
                            f"9:30 AM: Morning excursion: {a2}.",
                            f"12:00 PM: Delicious high-value lunch at {l1}.",
                            f"2:00 PM: {departure_transit_event}",
                        ],
                    },
                ],
            }

        return {
            "title": f"Romantic 3-Day {destination} Escape",
            "destination": destination,
            "lodging_choice": lodging,
            "total_budget_usd": budget["grand_total_usd"],
            "transit_logistics": transit_info,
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
                    "title": "Scenic Highlights, Balanced Culinary Delights & Evening Performance",
                    "events": [
                        f"9:30 AM: Morning excursion: {a2}.",
                        f"12:30 PM: Balanced culinary lunch at {l1}.",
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
                    "title": "Morning Exploration & Departure Transit Buffer",
                    "events": [
                        f"10:00 AM: Relaxed morning scenery and sights around {destination}.",
                        "12:30 PM: Farewell lunch before initiating departure logistics.",
                        f"2:30 PM: {departure_transit_event}",
                    ],
                },
            ],
        }
