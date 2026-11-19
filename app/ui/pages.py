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


def init_ui(memory_store: AsyncVectorMemory) -> None:
    """Initializes and mounts the NiceGUI web interface with modern boutique travel theme.

    Args:
        memory_store: Configured AsyncVectorMemory instance.
    """
    planner = TravelGeniePlanner(memory_store=memory_store)

    @ui.page("/")
    def index_page() -> None:
        """Main page containing conversational assistant and live itinerary canvas."""
        # Luxury Boutique Travel Palette (Warm Slate, Amber Gold, Emerald Teal)
        ui.colors(
            primary="#0F172A",  # Deep Slate Navy
            secondary="#D97706",  # Warm Amber Gold
            accent="#0D9488",  # Pacific Teal
            positive="#059669",  # Emerald Green
            warning="#EAB308",  # Sunburst Warning
            negative="#E11D48",  # Rose Red Alert
            info="#3B82F6",  # Sky Blue
        )

        # Page background gradient with subtle travel styling
        ui.query("body").style(
            "background: linear-gradient(135deg, #0F172A 0%, #1E293B 40%, #0F766E 100%); "
            "font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;"
        )

        _render_header()

        with ui.row().classes("w-full h-[calc(100vh-85px)] no-wrap gap-5 p-5"):
            # Left Pane: Conversational Chat (Frosted Glassmorphism)
            chat_col = ui.column().classes(
                "w-1/2 h-full bg-white/95 backdrop-blur-md rounded-2xl shadow-2xl p-5 border border-slate-200/80 flex flex-col"
            )

            # Right Pane: Interactive Trip Canvas (Frosted Modern Slate Canvas)
            canvas_col = ui.column().classes(
                "w-1/2 h-full bg-slate-50/95 backdrop-blur-md rounded-2xl shadow-2xl p-6 border border-slate-200/80 overflow-y-auto flex flex-col"
            )

            with chat_col:
                _render_chat_panel(planner, canvas_col)

            with canvas_col:
                _render_empty_canvas(canvas_col)


def _render_header() -> None:
    """Renders the top branding, travel badges, and observability links."""
    with ui.header().classes(
        "bg-slate-900/95 backdrop-blur-md text-white flex items-center justify-between px-8 py-3.5 shadow-lg border-b border-slate-700/50"
    ):
        with ui.row().classes("items-center gap-3"):
            ui.icon("travel_explore", size="34px").classes("text-amber-400 drop-shadow")
            with ui.column().classes("gap-0"):
                ui.label("TravelGenie").classes("text-xl font-extrabold tracking-tight text-white")
                ui.label("AI Luxury Travel Concierge").classes(
                    "text-xs font-medium text-slate-300 tracking-wider uppercase"
                )
            ui.badge("Boutique v0.2.0", color="amber-700").classes(
                "ml-2 text-xs font-semibold px-2 py-0.5 rounded-full"
            )

        with ui.row().classes("items-center gap-4"):
            ui.button(
                "Arize Phoenix Traces",
                icon="radar",
                on_click=lambda: ui.navigate.to("http://localhost:6006", new_tab=True),
            ).props("outline color=amber size=sm").classes(
                "rounded-lg text-amber-300 border-amber-400/50 hover:bg-amber-500/10"
            )
            with ui.row().classes("items-center gap-2 pl-3 border-l border-slate-700"):
                ui.icon("verified_user", size="20px").classes("text-emerald-400")
                ui.label("Shubhagam Gupta (VIP)").classes("text-sm font-semibold text-slate-100")


def _render_chat_panel(planner: TravelGeniePlanner, canvas: ui.column) -> None:
    """Renders conversational message history with modern chat bubbles and suggestion pills.

    Args:
        planner: TravelGeniePlanner instance.
        canvas: The right-hand column container to update.
    """
    with ui.row().classes("items-center justify-between w-full pb-3 border-b border-slate-100"):
        with ui.row().classes("items-center gap-2"):
            ui.icon("forum", size="22px").classes("text-slate-700")
            ui.label("Conversational Concierge").classes("text-base font-bold text-slate-800")
        ui.badge("Online", color="emerald").classes("text-xs px-2 py-0.5")

    chat_scroll = ui.scroll_area().classes("w-full flex-grow py-3 px-1 space-y-4")

    with chat_scroll:
        ui.chat_message(
            "Welcome, Shubhagam! I am your personal TravelGenie advisor. "
            "Whether you're dreaming of a romantic Napa Valley wine retreat, a lakeside alpine escape in Tahoe, "
            "or need live mountain pass weather advisories, I'm here to curate every detail.",
            name="TravelGenie Concierge",
            avatar="https://robohash.org/travelgenie.png?set=set4",
        )

    # Interactive Prompt Chips for fast exploration
    with ui.row().classes("w-full gap-2 py-2 overflow-x-auto no-wrap border-t border-slate-100"):
        ui.label("Quick Inquiries:").classes("text-xs font-semibold text-slate-400 self-center")

        def set_prompt(val: str) -> None:
            user_input.value = val

        ui.button(
            "🍷 Romantic Napa B&B + Wine & Music",
            on_click=lambda: set_prompt(
                "Plan a romantic trip to Napa for 2 I prefer wine tasting a B&B some activities and some time to enjoy music or show together."
            ),
        ).props("flat dense color=primary size=xs").classes(
            "bg-slate-100 hover:bg-slate-200 rounded-full text-slate-700 text-xs px-3"
        )

        ui.button(
            "🏔️ Pivot Tahoe under $1,000",
            on_click=lambda: set_prompt(
                "Its too expensive my budget is only $1000 this time. How about the same trip but to Lake Tahoe"
            ),
        ).props("flat dense color=primary size=xs").classes(
            "bg-slate-100 hover:bg-slate-200 rounded-full text-slate-700 text-xs px-3"
        )

        ui.button(
            "❄️ Tahoe Storm & Road Pass Safety",
            on_click=lambda: set_prompt(
                "what is the weather in Lake Tahoe today. Is it safe to travel there since we have storm coming in westcoast"
            ),
        ).props("flat dense color=negative size=xs").classes(
            "bg-rose-50 hover:bg-rose-100 text-rose-700 rounded-full text-xs px-3"
        )

    with ui.row().classes("w-full items-center gap-2 pt-2 border-t border-slate-100"):
        user_input = (
            ui.input(placeholder="Ask anything (e.g. Plan a romantic trip, change budget, check storm conditions)...")
            .classes("flex-grow rounded-xl")
            .props("outlined dense")
        )

        async def send_message() -> None:
            text = user_input.value.strip()
            if not text:
                return

            user_input.value = ""
            with chat_scroll:
                ui.chat_message(text, name="You", sent=True)

            spinner = ui.spinner(size="md", color="amber").classes("my-2 self-center")
            try:
                result = await planner.consult(_DEMO_USER_ID, text)
                spinner.delete()

                with chat_scroll:
                    ui.chat_message(
                        result["reply"],
                        name="TravelGenie Concierge",
                        avatar="https://robohash.org/travelgenie.png?set=set4",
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


def _render_empty_canvas(container: ui.column) -> None:
    """Renders modern placeholder when no itinerary is active."""
    with container:
        with ui.column().classes("w-full h-full items-center justify-center text-slate-400 gap-4 text-center"):
            ui.icon("nature_people", size="72px").classes("text-slate-300 drop-shadow")
            ui.label("Your Dynamic Trip Canvas").classes("text-xl font-bold text-slate-700")
            ui.label(
                "Tell TravelGenie where you would like to explore or click a quick suggestion.\n"
                "Your tailored itinerary, lodging spotlights, itemized budget, and storm safety advisories will render here in real time."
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

    container.clear()
    with container:
        # 1. Travel Hero Destination Banner
        with ui.card().classes(
            "w-full bg-gradient-to-r from-slate-900 to-indigo-950 text-white p-5 mb-4 rounded-xl shadow-lg border border-slate-700/60"
        ):
            with ui.row().classes("items-center justify-between w-full"):
                with ui.column().classes("gap-1"):
                    ui.label(itin.get("title", "Custom Travel Escape")).classes(
                        "text-2xl font-extrabold tracking-tight text-white"
                    )
                    with ui.row().classes("items-center gap-2"):
                        ui.icon("place", size="18px").classes("text-amber-400")
                        ui.label(itin.get("destination", "Destination")).classes("text-sm font-semibold text-slate-200")
                ui.badge("Curated for 2", color="emerald").classes(
                    "text-xs font-semibold px-2.5 py-1 rounded-md shadow-sm"
                )

        # 2. Live Storm & Safety Advisory Alert (if query pertains to weather/safety)
        if safety:
            _render_safety_card(safety)

        # 3. Itemized Budget Card
        _render_budget_card(budget)

        # 4. Lodging Spotlight Card
        _render_lodging_card(lodging)

        # 5. Day-by-Day Schedule Accordion
        _render_days_accordion(itin.get("days", []))

        # 6. Action Export Bar
        _render_export_actions()

    ui.notify("Trip Canvas reactively updated!", type="positive")


def _render_safety_card(safety: dict[str, Any]) -> None:
    """Renders high-visibility storm warning and mountain pass road safety status."""
    is_safe = safety.get("is_safe_to_travel", True)
    border_color = "border-emerald-300" if is_safe else "border-rose-400"
    bg_color = "bg-emerald-50/90" if is_safe else "bg-rose-50/95"
    text_color = "text-emerald-900" if is_safe else "text-rose-950"

    with ui.card().classes(f"w-full {bg_color} border {border_color} p-5 mb-4 rounded-xl shadow-md"):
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
        with ui.row().classes("w-full justify-between text-xs py-2 border-y border-rose-200/50 text-slate-700"):
            ui.label(f"🌡️ Temperature: {cw.get('temperature_f', 32):.0f}°F")
            ui.label(f"💨 Wind Gusts: Up to {cw.get('wind_gusts_mph', 45):.0f} mph")
            ui.label(f"🌨️ Conditions: {cw.get('conditions', 'Storm')}")

        # Mountain Passes Status
        passes = safety.get("mountain_passes", [])
        if passes:
            ui.label("🏔️ Highway Mountain Passes Status:").classes("text-xs font-bold text-slate-800 mt-2 mb-1")
            for p in passes:
                with ui.column().classes("w-full bg-white/80 p-2 rounded border border-rose-200 mb-1"):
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
    with ui.card().classes("w-full bg-white border border-slate-200 p-4 mb-4 rounded-xl shadow-sm"):
        with ui.row().classes("items-center justify-between w-full mb-2"):
            with ui.row().classes("items-center gap-2"):
                ui.icon("account_balance_wallet", size="20px").classes("text-emerald-600")
                ui.label("Itemized Estimated Budget (For 2 Adults)").classes("font-bold text-slate-800 text-sm")
            ui.label(f"Grand Total: ${budget.get('grand_total_usd', 0):,.2f}").classes(
                "font-extrabold text-base text-emerald-700"
            )

        with ui.row().classes("w-full justify-between text-xs text-slate-600 pt-1"):
            ui.label(f"🏨 Lodging: ${budget.get('lodging_total_usd', 0):,.2f}").classes(
                "bg-slate-100 px-2.5 py-1 rounded-md"
            )
            ui.label(f"🍽️ Dining: ${budget.get('dining_total_usd', 0):,.2f}").classes(
                "bg-slate-100 px-2.5 py-1 rounded-md"
            )
            ui.label(f"🎟️ Activities: ${budget.get('activities_total_usd', 0):,.2f}").classes(
                "bg-slate-100 px-2.5 py-1 rounded-md"
            )
            ui.label(f"🚗 Transit: ${budget.get('transport_total_usd', 0):,.2f}").classes(
                "bg-slate-100 px-2.5 py-1 rounded-md"
            )


def _render_lodging_card(lodging: dict[str, Any]) -> None:
    """Helper to render selected accommodation spotlight card."""
    with ui.card().classes("w-full bg-white border border-slate-200 p-4 mb-4 rounded-xl shadow-sm"):
        with ui.row().classes("items-center justify-between w-full"):
            with ui.row().classes("items-center gap-2"):
                ui.icon("hotel", size="22px").classes("text-indigo-600")
                ui.label(lodging.get("name", "Recommended Hotel")).classes("font-bold text-slate-900 text-base")
            ui.badge(f"${lodging.get('nightly_rate_usd', 350):,.0f} / night", color="indigo-700").classes(
                "text-xs font-bold px-2 py-0.5 rounded"
            )

        ui.label(f"📍 {lodging.get('location', '')}").classes("text-xs font-semibold text-slate-500 mt-1")
        ui.label(lodging.get("vibe", "")).classes("text-xs text-slate-700 mt-1 leading-relaxed")
        ui.label(f"🚶 {lodging.get('distance_to_dining', '')}").classes("text-xs text-slate-500 mt-1")


def _render_days_accordion(days: list[dict[str, Any]]) -> None:
    """Helper to render day-by-day collapsible schedule with timeline styling."""
    ui.label("📅 Tailored Itinerary Timeline").classes("text-base font-bold text-slate-800 mb-2")
    for day in days:
        with ui.expansion(f"Day {day.get('day', 1)}: {day.get('title', '')}", icon="calendar_today").classes(
            "w-full bg-white mb-2 shadow-sm border border-slate-200 rounded-xl text-slate-800 font-semibold"
        ):
            for event in day.get("events", []):
                ui.label(f"• {event}").classes("text-xs text-slate-700 py-1 pl-2 font-normal leading-relaxed")


def _render_export_actions() -> None:
    """Helper to render WhatsApp and Email export triggers."""
    with ui.row().classes("w-full justify-end gap-3 mt-4 pt-3 border-t border-slate-200"):

        def on_whatsapp() -> None:
            ui.notify("📱 Trip itinerary sent to WhatsApp successfully!", type="positive")

        def on_email() -> None:
            ui.notify("✉️ PDF Itinerary & Pass Safety Report sent to your email!", type="positive")

        ui.button("WhatsApp", icon="chat", on_click=on_whatsapp).props("color=emerald size=sm").classes("rounded-lg")
        ui.button("Email Plan", icon="email", on_click=on_email).props("color=primary size=sm").classes("rounded-lg")
