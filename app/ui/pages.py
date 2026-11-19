# =============================================================================
#  Filename: app/ui/pages.py
#
#  Short Description: NiceGUI reactive dual-pane frontend: Chat & Interactive Canvas.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Reactive web interface implementing conversational consultation and live trip canvas."""

from typing import Any, Dict, List
from nicegui import ui
from app.agent.planner import TravelGeniePlanner
from app.core.logger import logger
from app.memory.sqlite_memory import AsyncVectorMemory

_DEMO_USER_ID = "shubhagam_traveler"


def init_ui(memory_store: AsyncVectorMemory) -> None:
    """Initializes and mounts the NiceGUI web interface.

    Args:
        memory_store: Configured AsyncVectorMemory instance.
    """
    planner = TravelGeniePlanner(memory_store=memory_store)

    @ui.page("/")
    def index_page() -> None:
        """Main page containing conversational assistant and live itinerary canvas."""
        ui.colors(primary="#6366F1", secondary="#4F46E5", accent="#10B981")
        _render_header()

        with ui.row().classes("w-full h-[calc(100vh-80px)] no-wrap gap-4 p-4"):
            # Left Pane: Conversational Chat
            chat_col = ui.column().classes(
                "w-1/2 h-full bg-white rounded-xl shadow-md p-4 border border-gray-100"
            )

            # Right Pane: Interactive Trip Canvas
            canvas_col = ui.column().classes(
                "w-1/2 h-full bg-gray-50 rounded-xl shadow-md p-6 border border-gray-100 overflow-y-auto"
            )

            with chat_col:
                _render_chat_panel(planner, canvas_col)

            with canvas_col:
                _render_empty_canvas(canvas_col)


def _render_header() -> None:
    """Renders the top branding and status banner."""
    with ui.header().classes(
        "bg-indigo-900 text-white flex items-center justify-between px-6 py-3 shadow"
    ):
        with ui.row().classes("items-center gap-2"):
            ui.icon("travel_explore", size="32px").classes("text-emerald-400")
            ui.label("TravelGenie").classes("text-xl font-bold tracking-wide")
            ui.badge("Prototype v0.1.0", color="emerald").classes("ml-2")
        with ui.row().classes("items-center gap-3"):
            ui.button(
                "Phoenix Traces (Port 6006)",
                icon="insights",
                on_click=lambda: ui.navigate.to("http://localhost:6006", new_tab=True),
            ).props("flat color=emerald size=sm")
            ui.icon("account_circle", size="24px")
            ui.label("Shubhagam Gupta (VIP)").classes("text-sm font-medium")


def _render_chat_panel(planner: TravelGeniePlanner, canvas: ui.column) -> None:
    """Renders the conversational message history and input box.

    Args:
        planner: TravelGeniePlanner instance.
        canvas: The right-hand column container to update.
    """
    ui.label("💬 Travel Concierge").classes("text-lg font-bold text-gray-800 mb-2")
    chat_scroll = ui.scroll_area().classes("w-full flex-grow p-2 space-y-4")

    with chat_scroll:
        ui.chat_message(
            "Hello Shubhagam! I'm your TravelGenie concierge. "
            "Where are you thinking of going, or what kind of experience are you dreaming of?",
            name="TravelGenie",
            avatar="https://robohash.org/travelgenie.png?set=set4",
        )

    with ui.row().classes("w-full items-center gap-2 pt-2 border-t"):
        user_input = ui.input(
            placeholder="e.g. Planning a romantic weekend for 2 in Napa Valley with wine tasting and hiking..."
        ).classes("flex-grow")

        async def send_message() -> None:
            text = user_input.value.strip()
            if not text:
                return

            user_input.value = ""
            with chat_scroll:
                ui.chat_message(text, name="You", sent=True)

            spinner = ui.spinner(size="md").classes("my-2")
            try:
                result = await planner.consult(_DEMO_USER_ID, text)
                spinner.delete()

                with chat_scroll:
                    ui.chat_message(
                        result["reply"],
                        name="TravelGenie",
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
        ui.button(icon="send", on_click=send_message).props("round color=primary")


def _render_empty_canvas(container: ui.column) -> None:
    """Renders placeholder when no itinerary is active."""
    with container:
        with ui.column().classes("w-full h-full items-center justify-center text-gray-400 gap-3"):
            ui.icon("map", size="64px").classes("text-gray-300")
            ui.label("Your Day-by-Day Itinerary Canvas will appear here.").classes("text-lg font-medium")
            ui.label("Ask TravelGenie to plan your trip!").classes("text-sm text-gray-400")


def render_itinerary_canvas(container: ui.column, result: Dict[str, Any]) -> None:
    """Renders the comprehensive trip plan directly inside the right-hand canvas pane.

    Args:
        container: The right-hand column container to populate.
        result: Structured output dictionary from TravelGeniePlanner.
    """
    itin = result.get("itinerary", {})
    budget = result.get("budget", {})
    lodging = itin.get("lodging_choice", {})

    container.clear()
    with container:
        # Title Banner
        ui.label(f"✨ {itin.get('title', 'Your Custom Itinerary')}").classes("text-2xl font-bold text-indigo-900")
        ui.label(f"📍 {itin.get('destination', 'Destination')}").classes("text-md text-gray-600 mb-4")

        # Budget Summary Card
        _render_budget_card(budget)

        # Recommended Lodging Card
        _render_lodging_card(lodging)

        # Day-by-Day Schedule Accordion
        _render_days_accordion(itin.get("days", []))

        # Action Buttons (WhatsApp / Email)
        _render_export_actions()

    ui.notify("Updated Trip Canvas with customized plan!", type="positive")


def _render_budget_card(budget: Dict[str, float]) -> None:
    """Helper to render itemized cost breakdown."""
    with ui.card().classes("w-full bg-emerald-50 border border-emerald-200 p-4 mb-4 shadow-sm"):
        ui.label("💰 Estimated Budget Breakdown (For 2 People)").classes("font-bold text-emerald-800 text-sm")
        with ui.row().classes("w-full justify-between mt-2 text-sm text-emerald-950"):
            ui.label(f"Lodging (2 nights): ${budget.get('lodging_total_usd', 0):,.2f}")
            ui.label(f"Dining: ${budget.get('dining_total_usd', 0):,.2f}")
            ui.label(f"Activities: ${budget.get('activities_total_usd', 0):,.2f}")
            ui.label(f"Total: ${budget.get('grand_total_usd', 0):,.2f}").classes("font-bold text-base text-emerald-900")


def _render_lodging_card(lodging: Dict[str, Any]) -> None:
    """Helper to render selected accommodation card."""
    with ui.card().classes("w-full bg-white border border-gray-200 p-4 mb-4 shadow-sm"):
        with ui.row().classes("items-center justify-between w-full"):
            with ui.row().classes("items-center gap-2"):
                ui.icon("hotel", size="24px").classes("text-indigo-600")
                ui.label(lodging.get("name", "Recommended Hotel")).classes("font-bold text-gray-900 text-base")
            ui.badge(f"${lodging.get('nightly_rate_usd', 650):,.0f} / night", color="indigo").classes("text-sm")
        ui.label(lodging.get("vibe", "")).classes("text-sm text-gray-600 mt-1")
        ui.label(f"🚶 {lodging.get('distance_to_dining', '')}").classes("text-xs text-gray-500 mt-1")


def _render_days_accordion(days: List[Dict[str, Any]]) -> None:
    """Helper to render day-by-day collapsible schedule."""
    ui.label("📅 Day-by-Day Schedule").classes("text-lg font-bold text-gray-800 mb-2")
    for day in days:
        with ui.expansion(
            f"Day {day.get('day', 1)}: {day.get('title', '')}", icon="event"
        ).classes("w-full bg-white mb-2 shadow-sm border rounded-lg"):
            for event in day.get("events", []):
                ui.label(f"• {event}").classes("text-sm text-gray-700 py-1 pl-2")


def _render_export_actions() -> None:
    """Helper to render WhatsApp and Email export triggers."""
    with ui.row().classes("w-full justify-end gap-3 mt-4 pt-2 border-t"):
        def on_whatsapp() -> None:
            ui.notify("📱 Itinerary sent to your WhatsApp successfully!", type="positive")

        def on_email() -> None:
            ui.notify("✉️ PDF Itinerary sent to your registered email!", type="positive")

        ui.button("Send to WhatsApp", icon="chat", on_click=on_whatsapp).props("color=emerald")
        ui.button("Email Itinerary", icon="email", on_click=on_email).props("color=primary")
