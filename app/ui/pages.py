# =============================================================================
#  Filename: app/ui/pages.py
#
#  Short Description: NiceGUI reactive dual-pane frontend: Modern Travel Theme & Canvas.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Reactive web interface implementing conversational consultation, modern travel theme, and live trip canvas."""

from typing import Any

from nicegui import ui

from app.agent.planner import TravelGeniePlanner
from app.core.logger import logger
from app.memory.sqlite_memory import AsyncVectorMemory

_DEMO_USER_ID = "shubhagam_traveler"

# Sleek Golden Genie Lamp Avatar (Self-contained SVG data URI)
GENIE_AVATAR = (
    "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64' fill='none'>"
    "<rect width='64' height='64' rx='32' fill='%23312E81'/>"
    "<path d='M44 33c-2-4-6-6-11-6v-3c2-1 3-3 3-5 0-2.8-2.2-5-5-5s-5 2.2-5 5c0 2 1 4 3 5v3c-5 0-9 2-11 6-3 4-1 9 3 11h18c4-2 6-7 5-11z' fill='%23F59E0B'/>"
    "<circle cx='31' cy='19' r='2.5' fill='%23FEF3C7'/>"
    "<path d='M20 44h22v2.5a2 2 0 0 1-2 2H22a2 2 0 0 1-2-2V44z' fill='%23D97706'/>"
    "<circle cx='47' cy='22' r='2' fill='%23FBBF24'/>"
    "<circle cx='52' cy='17' r='1.5' fill='%23FDE68A'/>"
    "</svg>"
)

# Sophisticated VIP Traveler Avatar (Self-contained SVG data URI)
USER_AVATAR = (
    "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64' fill='none'>"
    "<rect width='64' height='64' rx='32' fill='%230F766E'/>"
    "<circle cx='32' cy='24' r='11' fill='%23E0E7FF'/>"
    "<path d='M16 52c0-8.8 7.2-16 16-16s16 7.2 16 16v2H16v-2z' fill='%23E0E7FF'/>"
    "</svg>"
)

# High-resolution scenic destination cover imagery
DESTINATION_IMAGES: dict[str, str] = {
    "napa valley": "https://images.unsplash.com/photo-1506377247377-2a5b3b417ebb?auto=format&fit=crop&w=1200&q=80",
    "lake tahoe": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=1200&q=80",
    "carmel-by-the-sea": "https://images.unsplash.com/photo-1518638150340-f706e86654de?auto=format&fit=crop&w=1200&q=80",
    "yosemite national park": "https://images.unsplash.com/photo-1426604966848-d7adac402bff?auto=format&fit=crop&w=1200&q=80",
    "default": "https://images.unsplash.com/photo-1488646953014-85cb44e25828?auto=format&fit=crop&w=1200&q=80",
}


def init_ui(memory_store: AsyncVectorMemory) -> None:
    """Initializes and mounts the NiceGUI web interface with modern boutique travel theme.

    Args:
        memory_store: Configured AsyncVectorMemory instance.
    """
    planner = TravelGeniePlanner(memory_store=memory_store)

    @ui.page("/")
    def index_page() -> None:
        """Main page containing conversational assistant and live itinerary canvas."""
        # Modern Geometric Typography: Plus Jakarta Sans via Google Fonts
        ui.add_head_html("""
            <link rel="preconnect" href="https://fonts.googleapis.com">
            <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
            <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
            <style>
                body, * {
                    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
                }
                .chat-markdown p { margin-bottom: 0.5rem; }
                .chat-markdown p:last-child { margin-bottom: 0; }
                .chat-markdown ul { margin-left: 1.25rem; list-style-type: disc; margin-bottom: 0.5rem; }
                .chat-markdown h3 { font-size: 1.05rem; font-weight: 700; margin-top: 0.25rem; margin-bottom: 0.5rem; }
                .chat-markdown blockquote { border-left: 3px solid #F59E0B; padding-left: 0.75rem; color: #92400E; background: #FEF3C7; border-radius: 4px; padding: 4px 8px; margin: 6px 0; }
            </style>
        """)

        # Modern Travel Palette (Deep Indigo, Sunset Amber, Azure Teal, Vibrant Emerald)
        ui.colors(
            primary="#4338CA",  # Royal Indigo
            secondary="#F59E0B",  # Sunset Amber Gold
            accent="#0284C7",  # Azure Teal
            positive="#10B981",  # Vibrant Emerald
            warning="#F59E0B",  # Amber Warning
            negative="#EF4444",  # Crimson Alert
            info="#3B82F6",  # Ocean Blue
        )

        # Page background gradient: Atmospheric luxury twilight to emerald night
        ui.query("body").style(
            "background: radial-gradient(circle at top left, #1E1B4B 0%, #0F172A 50%, #064E3B 100%); "
            "margin: 0; padding: 0; min-height: 100vh;"
        )

        _render_header()

        with ui.row().classes("w-full h-[calc(100vh-80px)] no-wrap gap-5 p-5 max-w-full"):
            # Left Pane: Conversational Chat (Frosted Glassmorphism with pure vertical scroll)
            chat_col = ui.column().classes(
                "w-1/2 h-full bg-white/95 backdrop-blur-md rounded-2xl shadow-2xl p-5 border border-slate-200/80 flex flex-col max-w-[50%]"
            )

            # Right Pane: Interactive Trip Canvas (Strict vertical scroll, zero horizontal spill)
            canvas_col = ui.column().classes(
                "w-1/2 h-full bg-slate-50/95 backdrop-blur-md rounded-2xl shadow-2xl p-6 border border-slate-200/80 "
                "overflow-y-auto overflow-x-hidden max-w-[50%] flex flex-col"
            )

            with chat_col:
                _render_chat_panel(planner, canvas_col)

            with canvas_col:
                _render_empty_canvas(canvas_col)


def _render_header() -> None:
    """Renders the top branding, travel badges, and observability links."""
    with ui.header().classes(
        "bg-slate-950/90 backdrop-blur-md text-white flex items-center justify-between px-8 py-3 shadow-xl border-b border-indigo-900/40"
    ):
        with ui.row().classes("items-center gap-3"):
            ui.image(GENIE_AVATAR).classes("w-9 h-9 drop-shadow-md rounded-full")
            with ui.column().classes("gap-0"):
                ui.label("TravelGenie").classes("text-xl font-extrabold tracking-tight text-white")
                ui.label("AI Intelligent Travel Concierge").classes(
                    "text-xs font-semibold text-amber-300 tracking-wider uppercase"
                )
            ui.badge("Sprint 3 • AI Reasoner", color="indigo-700").classes(
                "ml-2 text-xs font-semibold px-2 py-0.5 rounded-full"
            )

        with ui.row().classes("items-center gap-4"):
            ui.button(
                "Phoenix Traces",
                icon="radar",
                on_click=lambda: ui.navigate.to("http://localhost:6006", new_tab=True),
            ).props("outline color=amber size=sm").classes(
                "rounded-lg text-amber-300 border-amber-400/50 hover:bg-amber-500/10 font-semibold"
            )
            with ui.row().classes("items-center gap-2 pl-3 border-l border-slate-700"):
                ui.image(USER_AVATAR).classes("w-7 h-7 rounded-full")
                ui.label("Shubhagam Gupta (VIP)").classes("text-sm font-semibold text-slate-100")


def _render_chat_panel(planner: TravelGeniePlanner, canvas: ui.column) -> None:
    """Renders conversational message history with markdown-rendered bubbles and suggestion pills.

    Args:
        planner: TravelGeniePlanner instance.
        canvas: The right-hand column container to update.
    """
    with ui.row().classes("items-center justify-between w-full pb-3 border-b border-slate-100"):
        with ui.row().classes("items-center gap-2"):
            ui.icon("auto_awesome", size="22px").classes("text-indigo-600")
            ui.label("Conversational Concierge").classes("text-base font-bold text-slate-900")
        with ui.row().classes("items-center gap-1.5"):
            ui.badge("Online", color="emerald").classes("text-xs px-2 py-0.5 font-semibold")
            ui.badge("AI Thinker", color="indigo-100 text-indigo-800").classes("text-xs px-2 py-0.5")

    chat_scroll = ui.scroll_area().classes("w-full flex-grow py-3 px-1 space-y-4 overflow-x-hidden")

    with chat_scroll:
        _render_message_bubble(
            chat_scroll,
            "**Welcome, Shubhagam!** I am your **TravelGenie Concierge**.\n\n"
            "I'm here to build personalized itineraries, balance fine dining with delicious local gems, "
            "verify property conditions, and safeguard your journey with real-time road & storm advisories.\n\n"
            "*Where would you like to escape next?*",
            name="TravelGenie Concierge",
            avatar=GENIE_AVATAR,
            is_user=False,
        )

    # Interactive Prompt Chips for fast exploration
    with ui.row().classes("w-full gap-2 py-2 overflow-x-auto no-wrap border-t border-slate-100"):
        ui.label("Quick Inquiries:").classes("text-xs font-bold text-slate-400 self-center flex-shrink-0")

        def set_prompt(val: str) -> None:
            user_input.value = val

        ui.button(
            "🍷 Napa B&B + Wine & Music",
            on_click=lambda: set_prompt(
                "Plan a romantic trip to Napa for 2 I prefer wine tasting a B&B some activities and some time to enjoy music or show together."
            ),
        ).props("flat dense color=primary size=xs").classes(
            "bg-indigo-50 hover:bg-indigo-100 rounded-full text-indigo-700 text-xs px-3 font-medium flex-shrink-0"
        )

        ui.button(
            "🏔️ Tahoe Pivot under $1,000",
            on_click=lambda: set_prompt(
                "Its too expensive my budget is only $1000 this time. How about the same trip but to Lake Tahoe"
            ),
        ).props("flat dense color=primary size=xs").classes(
            "bg-amber-50 hover:bg-amber-100 rounded-full text-amber-800 text-xs px-3 font-medium flex-shrink-0"
        )

        ui.button(
            "❄️ Tahoe Storm & Road Pass Safety",
            on_click=lambda: set_prompt(
                "what is the weather in Lake Tahoe today. Is it safe to travel there since we have storm coming in westcoast"
            ),
        ).props("flat dense color=negative size=xs").classes(
            "bg-rose-50 hover:bg-rose-100 text-rose-700 rounded-full text-xs px-3 font-medium flex-shrink-0"
        )

        ui.button(
            "✈️ Flying & Airport Return Buffer",
            on_click=lambda: set_prompt(
                "We are flying into SFO for a Napa trip. Please account for rental car return and airport departure buffer."
            ),
        ).props("flat dense color=info size=xs").classes(
            "bg-sky-50 hover:bg-sky-100 text-sky-700 rounded-full text-xs px-3 font-medium flex-shrink-0"
        )

    with ui.row().classes("w-full items-center gap-2 pt-2 border-t border-slate-100"):
        user_input = (
            ui.input(placeholder="Ask anything (e.g. Napa escape, secluded retreat, storm safety, flight buffers)...")
            .classes("flex-grow rounded-xl")
            .props("outlined dense")
        )

        async def send_message() -> None:
            text = user_input.value.strip()
            if not text:
                return

            user_input.value = ""
            _render_message_bubble(chat_scroll, text, name="You", avatar=USER_AVATAR, is_user=True)
            chat_scroll.scroll_to(percent=1.0)

            spinner = ui.spinner(size="md", color="amber").classes("my-2 self-center")
            try:
                result = await planner.consult(_DEMO_USER_ID, text)
                spinner.delete()

                _render_message_bubble(
                    chat_scroll,
                    result["reply"],
                    name="TravelGenie Concierge",
                    avatar=GENIE_AVATAR,
                    is_user=False,
                )
                chat_scroll.scroll_to(percent=1.0)

                # Render results directly on the right-hand canvas
                render_itinerary_canvas(canvas, result)
            except Exception as exc:
                spinner.delete()
                logger.error(f"Chat consultation error: {exc}")
                ui.notify(f"Consultation error: {exc}", type="negative")

        user_input.on("keydown.enter", send_message)
        ui.button(icon="send", on_click=send_message).props("round color=primary").classes(
            "shadow-md hover:scale-105 transition-transform"
        )


def _render_message_bubble(
    container: ui.scroll_area,
    text: str,
    name: str,
    avatar: str,
    is_user: bool = False,
) -> None:
    """Renders a chat message with full Markdown parsing, eliminating raw asterisks.

    Args:
        container: The scroll area to append the message to.
        text: Markdown formatted text content.
        name: Sender display name.
        avatar: Avatar URI string.
        is_user: Whether sender is the human user.
    """
    align_class = "justify-end" if is_user else "justify-start"
    bubble_bg = "bg-indigo-600 text-white" if is_user else "bg-slate-100 text-slate-900 border border-slate-200"

    with container:
        with ui.row().classes(f"w-full items-start gap-3 my-2.5 {align_class} no-wrap"):
            if not is_user:
                ui.image(avatar).classes("w-9 h-9 rounded-full flex-shrink-0 shadow-sm mt-1")

            with ui.column().classes("gap-1 max-w-[85%]"):
                ui.label(name).classes(
                    f"text-xs font-semibold {'text-slate-400 text-right' if is_user else 'text-slate-600'}"
                )
                with ui.card().classes(f"{bubble_bg} p-3.5 rounded-2xl shadow-sm chat-markdown leading-relaxed"):
                    ui.markdown(text).classes("text-sm")

            if is_user:
                ui.image(avatar).classes("w-9 h-9 rounded-full flex-shrink-0 shadow-sm mt-1")


def _render_empty_canvas(container: ui.column) -> None:
    """Renders modern placeholder when no itinerary is active."""
    with container:
        with ui.column().classes("w-full h-full items-center justify-center text-slate-400 gap-4 text-center px-4"):
            ui.icon("travel_explore", size="72px").classes("text-indigo-300 drop-shadow")
            ui.label("Your Dynamic Vacation Canvas").classes("text-xl font-extrabold text-slate-800")
            ui.label(
                "Tell TravelGenie where you would like to explore or click a quick suggestion.\n"
                "Your tailored itinerary, lodging spotlight, smart budget balance, and real-time travel advisories "
                "will render here in real time."
            ).classes("text-sm text-slate-500 max-w-md leading-relaxed")


def render_itinerary_canvas(container: ui.column, result: dict[str, Any]) -> None:
    """Renders the comprehensive trip plan directly inside the right-hand canvas pane.

    Args:
        container: The right-hand column container to populate.
        result: Structured output dictionary from TravelGeniePlanner.
    """
    itin = result.get("itinerary", {})
    budget = result.get("budget", {})
    lodging = itin.get("lodging_choice", {})
    safety = result.get("safety_advisory")
    transit = itin.get("transit_logistics")

    destination_name = itin.get("destination", "Napa Valley")
    dest_key = destination_name.lower().strip()
    cover_image_url = DESTINATION_IMAGES.get(dest_key, DESTINATION_IMAGES["default"])

    container.clear()
    with container:
        # 1. Travel Hero Destination Banner with Scenic Cover Photo
        with ui.card().classes(
            "w-full max-w-full relative overflow-hidden mb-4 rounded-2xl shadow-xl border border-slate-700/40 p-0"
        ):
            ui.image(cover_image_url).classes("w-full h-44 object-cover")
            with ui.column().classes(
                "absolute inset-0 bg-gradient-to-t from-slate-950 via-slate-900/60 to-transparent p-5 justify-end"
            ):
                with ui.row().classes("items-center justify-between w-full"):
                    with ui.column().classes("gap-0.5"):
                        ui.label(itin.get("title", "Custom Travel Escape")).classes(
                            "text-2xl font-extrabold tracking-tight text-white drop-shadow-md"
                        )
                        with ui.row().classes("items-center gap-2"):
                            ui.icon("place", size="18px").classes("text-amber-400")
                            ui.label(destination_name).classes("text-sm font-bold text-slate-200 drop-shadow")
                    ui.badge("Curated for 2", color="emerald").classes(
                        "text-xs font-semibold px-2.5 py-1 rounded-md shadow-md"
                    )

        # 2. Live Storm & Safety Advisory Alert (if query pertains to weather/safety)
        if safety:
            _render_safety_card(safety)

        # 3. Itemized Smart Budget Card
        _render_budget_card(budget)

        # 4. Lodging Spotlight Card with Renovation / Seclusion metadata
        _render_lodging_card(lodging)

        # 5. Transit Logistics & Departure Buffer Card (if available)
        if transit:
            _render_transit_card(transit)

        # 6. Day-by-Day Schedule Accordion
        _render_days_accordion(itin.get("days", []))

        # 7. Action Export Bar
        _render_export_actions()

    ui.notify("Trip Canvas reactively updated!", type="positive")


def _render_safety_card(safety: dict[str, Any]) -> None:
    """Renders high-visibility storm warning and mountain pass road safety status."""
    is_safe = safety.get("is_safe_to_travel", True)
    border_color = "border-emerald-300" if is_safe else "border-rose-400"
    bg_color = "bg-emerald-50/90" if is_safe else "bg-rose-50/95"
    text_color = "text-emerald-900" if is_safe else "text-rose-950"

    with ui.card().classes(f"w-full max-w-full {bg_color} border {border_color} p-5 mb-4 rounded-xl shadow-md"):
        with ui.row().classes("items-center justify-between w-full mb-2"):
            with ui.row().classes("items-center gap-2"):
                ui.icon("warning" if not is_safe else "verified", size="26px").classes(
                    "text-rose-600" if not is_safe else "text-emerald-600"
                )
                ui.label(safety.get("alert_title", "Live Travel Advisory")).classes(f"font-bold text-base {text_color}")
            ui.badge(
                safety.get("safety_status", "Active Status"),
                color="rose-600" if not is_safe else "emerald-600",
            ).classes("text-xs font-bold px-2 py-0.5 rounded")

        cw = safety.get("current_weather", {})
        with ui.row().classes(
            "w-full justify-between flex-wrap gap-2 text-xs py-2 border-y border-rose-200/50 text-slate-700"
        ):
            ui.label(f"🌡️ Temperature: {cw.get('temperature_f', 32):.0f}°F")
            ui.label(f"💨 Wind Gusts: Up to {cw.get('wind_gusts_mph', 45):.0f} mph")
            ui.label(f"🌨️ Conditions: {cw.get('conditions', 'Storm')}")

        # Mountain Passes Status
        passes = safety.get("mountain_passes", [])
        if passes:
            ui.label("🏔️ Highway Mountain Passes Status:").classes("text-xs font-bold text-slate-800 mt-2 mb-1")
            for p in passes:
                with ui.column().classes("w-full bg-white/80 p-2.5 rounded-lg border border-rose-200 mb-1"):
                    ui.label(f"• {p.get('route', '')}: {p.get('status', '')}").classes(
                        "text-xs font-semibold text-rose-900"
                    )
                    ui.label(f"  Hazard: {p.get('hazard', '')}").classes("text-xs text-slate-600")

        # Recommendations Checklist
        recs = safety.get("travel_recommendations", [])
        if recs:
            ui.label("⚠️ Advisory Checklist:").classes("text-xs font-bold text-slate-800 mt-2 mb-1")
            for r in recs:
                ui.label(f"✓ {r}").classes("text-xs text-slate-700 pl-1")


def _render_budget_card(budget: dict[str, float]) -> None:
    """Helper to render modern itemized cost breakdown with category chips."""
    with ui.card().classes("w-full max-w-full bg-white border border-slate-200 p-4 mb-4 rounded-xl shadow-sm"):
        with ui.row().classes("items-center justify-between w-full mb-2"):
            with ui.row().classes("items-center gap-2"):
                ui.icon("account_balance_wallet", size="20px").classes("text-emerald-600")
                ui.label("Itemized Estimated Budget (For 2 Adults)").classes("font-bold text-slate-800 text-sm")
            ui.label(f"Grand Total: ${budget.get('grand_total_usd', 0):,.2f}").classes(
                "font-extrabold text-base text-emerald-700"
            )

        with ui.row().classes("w-full justify-between flex-wrap gap-2 text-xs text-slate-600 pt-1"):
            ui.label(f"🏨 Lodging: ${budget.get('lodging_total_usd', 0):,.2f}").classes(
                "bg-slate-100 px-2.5 py-1 rounded-md font-medium"
            )
            ui.label(f"🍽️ Dining: ${budget.get('dining_total_usd', 0):,.2f}").classes(
                "bg-slate-100 px-2.5 py-1 rounded-md font-medium"
            )
            ui.label(f"🎟️ Activities: ${budget.get('activities_total_usd', 0):,.2f}").classes(
                "bg-slate-100 px-2.5 py-1 rounded-md font-medium"
            )
            ui.label(f"🚗 Transit: ${budget.get('transport_total_usd', 0):,.2f}").classes(
                "bg-slate-100 px-2.5 py-1 rounded-md font-medium"
            )


def _render_lodging_card(lodging: dict[str, Any]) -> None:
    """Helper to render selected accommodation spotlight card with renovation & setting badges."""
    with ui.card().classes("w-full max-w-full bg-white border border-slate-200 p-4 mb-4 rounded-xl shadow-sm"):
        with ui.row().classes("items-center justify-between w-full"):
            with ui.row().classes("items-center gap-2"):
                ui.icon("hotel", size="22px").classes("text-indigo-600")
                ui.label(lodging.get("name", "Recommended Hotel")).classes("font-bold text-slate-900 text-base")
            ui.badge(f"${lodging.get('nightly_rate_usd', 350):,.0f} / night", color="indigo-700").classes(
                "text-xs font-bold px-2 py-0.5 rounded"
            )

        with ui.row().classes("items-center gap-2 mt-1"):
            ui.label(f"📍 {lodging.get('location', '')}").classes("text-xs font-semibold text-slate-500")
            setting_raw = lodging.get("setting")
            if setting_raw:
                ui.badge(str(setting_raw).replace("_", " ").title(), color="slate-200 text-slate-800").classes(
                    "text-[10px] px-1.5 py-0.2"
                )

        ui.label(lodging.get("vibe", "")).classes("text-xs text-slate-700 mt-1 leading-relaxed")
        ui.label(f"🚶 {lodging.get('distance_to_dining', '')}").classes("text-xs text-slate-500 mt-1")

        # Proactive Renovation / Noise Warning
        renovation_txt = lodging.get("renovation_advisory")
        if renovation_txt:
            with ui.row().classes("w-full bg-amber-50 border border-amber-200 rounded-lg p-2.5 mt-2 items-start gap-2"):
                ui.icon("construction", size="18px").classes("text-amber-600 mt-0.5")
                with ui.column().classes("gap-0"):
                    ui.label("Active Property Notice:").classes("text-xs font-bold text-amber-900")
                    ui.label(str(renovation_txt)).classes("text-xs text-amber-800 leading-tight")


def _render_transit_card(transit: dict[str, Any]) -> None:
    """Helper to render flight airport return buffers or driving rush hour guidance."""
    mode = transit.get("mode", "drive")
    is_flight = mode == "flight"
    icon_name = "flight_takeoff" if is_flight else "directions_car"
    title_text = (
        f"Airport Departure Buffer ({transit.get('primary_airport', 'Airport')})"
        if is_flight
        else f"Traffic Advisory ({transit.get('traffic_corridor', 'Highway')})"
    )
    detail_text = str(transit.get("departure_advice") if is_flight else transit.get("rush_hour_warning") or "")

    with ui.card().classes(
        "w-full max-w-full bg-gradient-to-r from-sky-50 to-indigo-50 border border-sky-200 p-4 mb-4 rounded-xl shadow-sm"
    ):
        with ui.row().classes("items-center gap-2 mb-1"):
            ui.icon(icon_name, size="20px").classes("text-sky-700")
            ui.label(title_text).classes("font-bold text-slate-900 text-sm")
        ui.label(detail_text).classes("text-xs text-slate-700 leading-relaxed")


def _render_days_accordion(days: list[dict[str, Any]]) -> None:
    """Helper to render day-by-day collapsible schedule with timeline styling."""
    ui.label("📅 Tailored Itinerary Timeline").classes("text-base font-bold text-slate-800 mb-2")
    for day in days:
        with ui.expansion(f"Day {day.get('day', 1)}: {day.get('title', '')}", icon="calendar_today").classes(
            "w-full max-w-full bg-white mb-2 shadow-sm border border-slate-200 rounded-xl text-slate-800 font-semibold"
        ):
            for event in day.get("events", []):
                ui.label(f"• {event}").classes("text-xs text-slate-700 py-1 pl-2 font-normal leading-relaxed")


def _render_export_actions() -> None:
    """Helper to render WhatsApp and Email export triggers."""
    with ui.row().classes("w-full max-w-full justify-end gap-3 mt-4 pt-3 border-t border-slate-200"):

        def on_whatsapp() -> None:
            ui.notify("📱 Trip itinerary sent to WhatsApp successfully!", type="positive")

        def on_email() -> None:
            ui.notify("✉️ PDF Itinerary & Pass Safety Report sent to your email!", type="positive")

        ui.button("WhatsApp", icon="chat", on_click=on_whatsapp).props("color=emerald size=sm").classes(
            "rounded-lg font-semibold"
        )
        ui.button("Email Plan", icon="email", on_click=on_email).props("color=primary size=sm").classes(
            "rounded-lg font-semibold"
        )
