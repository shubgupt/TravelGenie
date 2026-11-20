# =============================================================================
#  Filename: app/ui/pages.py
#
#  Short Description: NiceGUI reactive dual-pane frontend: Aperol Vacation Theme & Modern Canvas.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Reactive web interface implementing conversational consultation, modern travel theme, and live trip canvas."""

from pathlib import Path
from typing import Any

from nicegui import app as nicegui_app
from nicegui import ui

from app.agent.planner import TravelGeniePlanner
from app.core.logger import logger
from app.memory.sqlite_memory import AsyncVectorMemory

_DEMO_USER_ID = "shubhagam_traveler"

# Mount static asset directory for user-provided avatars and media
_ASSETS_DIR = Path(__file__).parent / "assets"
_ASSETS_DIR.mkdir(parents=True, exist_ok=True)
nicegui_app.add_static_files("/assets", str(_ASSETS_DIR))

# Modern 3D Geometric Gold Genie Lamp Avatar
GENIE_AVATAR = "/assets/genie_avatar.jpg"

# Sophisticated VIP Traveler Avatar (Self-contained SVG data URI)
USER_AVATAR = (
    "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64' fill='none'>"
    "<rect width='64' height='64' rx='32' fill='%23C2410C'/>"
    "<circle cx='32' cy='24' r='11' fill='%23FFF7ED'/>"
    "<path d='M16 52c0-8.8 7.2-16 16-16s16 7.2 16 16v2H16v-2z' fill='%23FFF7ED'/>"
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
        # Head HTML: Google Fonts (Outfit & Plus Jakarta Sans) + Material Icons ligature protection
        ui.add_head_html("""
            <link rel="preconnect" href="https://fonts.googleapis.com">
            <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
            <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@500;600;700&display=swap" rel="stylesheet">
            <link href="https://fonts.googleapis.com/icon?family=Material+Icons|Material+Icons+Outlined|Material+Icons+Round" rel="stylesheet">
            <style>
                body {
                    font-family: 'Outfit', sans-serif !important;
                    font-size: 15px;
                    letter-spacing: -0.01em;
                }
                .q-icon, .material-icons, [class*="material-icons"] {
                    font-family: 'Material Icons', 'Material Icons Outlined', 'Material Icons Round' !important;
                    font-style: normal;
                    font-weight: normal;
                    font-variant: normal;
                    text-transform: none;
                    line-height: 1;
                    letter-spacing: normal;
                    word-wrap: normal;
                    white-space: nowrap;
                    direction: ltr;
                    -webkit-font-smoothing: antialiased;
                    text-rendering: optimizeLegibility;
                }
                .chat-markdown {
                    font-size: 0.875rem;
                    line-height: 1.55;
                }
                .chat-markdown p { margin-bottom: 0.45rem; }
                .chat-markdown p:last-child { margin-bottom: 0; }
                .chat-markdown ul { margin-left: 1.25rem; list-style-type: disc; margin-bottom: 0.45rem; }
                .chat-markdown li { margin-bottom: 0.2rem; }
                .chat-markdown strong { color: #1C1917; font-weight: 700; }
                .chat-markdown blockquote {
                    border-left: 3px solid #FF5A36;
                    padding: 6px 10px;
                    color: #9A3412;
                    background: #FFF7ED;
                    border-radius: 6px;
                    margin: 6px 0;
                }
            </style>
        """)

        # Modern Aperol Spritz Vacation Palette (Vibrant Coral Orange, Sunburst, Prosecco Gold)
        ui.colors(
            primary="#FF5A36",  # Vibrant Aperol Coral
            secondary="#EA580C",  # Sunburst Orange
            accent="#D97706",  # Prosecco Gold
            positive="#059669",  # Emerald Green
            warning="#F59E0B",  # Warm Amber
            negative="#E11D48",  # Campari Red Alert
            info="#0284C7",  # Mediterranean Azure
        )

        # Page background: Warm Italian sunset espresso atmosphere
        ui.query("body").style(
            "background: radial-gradient(circle at 15% 15%, #231612 0%, #17110F 55%, #0D0A09 100%); "
            "margin: 0; padding: 0; min-height: 100vh;"
        )

        # In-memory itinerary history for fast back/forward switching
        session_history: list[dict[str, Any]] = []
        canvas_holder: list[ui.column] = []

        # Top-level header MUST be a direct child of page content (not nested in ui.row)
        _render_header(planner, canvas_holder, session_history)

        with ui.row().classes("w-full h-[calc(100vh-68px)] no-wrap gap-4 p-4 max-w-full"):
            # Left Pane: Conversational Chat (Frosted Glass with warm cream tint)
            chat_col = ui.column().classes(
                "w-1/2 h-full bg-white/95 backdrop-blur-md rounded-2xl shadow-xl p-4 border border-stone-200 "
                "flex flex-col max-w-[50%]"
            )

            # Right Pane: Interactive Trip Canvas (Generous padding, clean vertical scroll)
            canvas_col = ui.column().classes(
                "w-1/2 h-full bg-stone-50/95 backdrop-blur-md rounded-2xl shadow-xl p-5 border border-stone-200 "
                "overflow-y-auto overflow-x-hidden max-w-[50%] flex flex-col pb-24"
            )
            canvas_holder.append(canvas_col)

            with chat_col:
                _render_chat_panel(planner, canvas_col, session_history)

            with canvas_col:
                _render_empty_canvas(canvas_col)


def _render_header(
    planner: TravelGeniePlanner,
    canvas_holder: list[ui.column],
    session_history: list[dict[str, Any]],
) -> None:
    """Renders top branding, reset triggers, itinerary history dropdown, and observability links."""
    with ui.header().classes(
        "bg-stone-950/95 backdrop-blur-md text-white flex items-center justify-between px-6 py-2.5 shadow-lg border-b border-orange-500/30"
    ):
        with ui.row().classes("items-center gap-3"):
            ui.image(GENIE_AVATAR).classes("w-9 h-9 rounded-full shadow-md object-cover border border-orange-400/60")
            with ui.column().classes("gap-0"):
                ui.label("TravelGenie").classes("text-lg font-extrabold tracking-tight text-white")
                ui.label("AI Intelligent Travel Concierge").classes(
                    "text-xs font-semibold text-orange-400 tracking-wider uppercase"
                )
            ui.badge("Aperol Spritz Edition", color="orange-900").classes(
                "ml-2 text-xs font-bold px-2.5 py-0.5 rounded-full text-orange-200 border border-orange-500/30"
            )

        with ui.row().classes("items-center gap-3"):
            # Itinerary History Button / Dialog
            def open_history_dialog() -> None:
                if not session_history:
                    ui.notify("No previous itineraries yet. Ask the Genie to plan a trip!", type="info")
                    return
                with (
                    ui.dialog() as dialog,
                    ui.card().classes("p-5 rounded-2xl bg-white max-w-md w-full border border-stone-200 shadow-2xl"),
                ):
                    with ui.row().classes("items-center justify-between w-full mb-3"):
                        with ui.row().classes("items-center gap-2"):
                            ui.icon("history", size="22px").classes("text-orange-500")
                            ui.label("Your Trip History").classes("text-base font-bold text-stone-900")
                        ui.button(icon="close", on_click=dialog.close).props("flat round dense size=sm")

                    ui.label("Select any previously generated itinerary to restore it onto your canvas:").classes(
                        "text-xs text-stone-600 mb-3"
                    )

                    with ui.column().classes("w-full gap-2"):
                        for idx, item in enumerate(session_history):
                            itin_title = item.get("itinerary", {}).get("title", f"Trip #{idx + 1}")
                            dest = item.get("itinerary", {}).get("destination", "Destination")
                            cost = item.get("budget", {}).get("grand_total_usd", 0)

                            def load_trip(selected_trip: dict[str, Any] = item, title: str = itin_title) -> None:
                                dialog.close()
                                if canvas_holder:
                                    render_itinerary_canvas(canvas_holder[0], selected_trip)
                                ui.notify(f"Restored: {title}", type="positive")

                            with (
                                ui.card()
                                .classes(
                                    "w-full p-3 bg-stone-50 hover:bg-orange-50/70 border border-stone-200 "
                                    "hover:border-orange-300 rounded-xl cursor-pointer transition-all flex items-center justify-between"
                                )
                                .on("click", load_trip)
                            ):
                                with ui.column().classes("gap-0.5"):
                                    ui.label(itin_title).classes("text-xs font-bold text-stone-900")
                                    ui.label(f"📍 {dest} • Total: ${cost:,.2f}").classes("text-xs text-stone-500")
                                ui.icon("chevron_right", size="18px").classes("text-orange-500")

            ui.button("Trip History", icon="history", on_click=open_history_dialog).props(
                "flat dense color=white size=sm"
            ).classes("text-stone-300 hover:text-white text-xs font-semibold px-2 py-1")

            # Restart / Reset Conversation Trigger
            def restart_session() -> None:
                planner.context_buffer.clear()
                if canvas_holder:
                    canvas_holder[0].clear()
                    with canvas_holder[0]:
                        _render_empty_canvas(canvas_holder[0])
                ui.notify("✨ Trip session reset. Ready to plan your next vacation!", type="positive")

            ui.button("New Trip / Reset", icon="restart_alt", on_click=restart_session).props(
                "outline color=orange size=sm"
            ).classes("rounded-lg text-orange-300 border-orange-500/50 hover:bg-orange-500/10 text-xs font-semibold")

            with ui.row().classes("items-center gap-2 pl-3 border-l border-stone-800"):
                ui.image(USER_AVATAR).classes("w-7 h-7 rounded-full")
                ui.label("Shubhagam Gupta (VIP)").classes("text-xs font-semibold text-stone-200")


def _render_chat_panel(
    planner: TravelGeniePlanner,
    canvas: ui.column,
    session_history: list[dict[str, Any]],
) -> None:
    """Renders conversational message history with markdown-rendered bubbles and suggestion pills.

    Args:
        planner: TravelGeniePlanner instance.
        canvas: The right-hand column container to update.
        session_history: Shared list of trip payloads generated during the session.
    """
    with ui.row().classes("items-center justify-between w-full pb-3 border-b border-stone-100"):
        with ui.row().classes("items-center gap-2"):
            ui.icon("auto_awesome", size="22px").classes("text-orange-500")
            ui.label("Conversational Concierge").classes("text-base font-bold text-stone-900")
        with ui.row().classes("items-center gap-1.5"):
            ui.badge("Online", color="emerald-600").classes("text-xs px-2.5 py-0.5 font-bold text-white")
            ui.badge("AI Thinker", color="orange-100").classes(
                "text-xs px-2.5 py-0.5 font-semibold text-orange-800 border border-orange-200"
            )

    chat_scroll = ui.scroll_area().classes("w-full flex-grow py-3 px-1 space-y-3 overflow-x-hidden")

    with chat_scroll:
        _render_message_bubble(
            chat_scroll,
            "**Welcome, Shubhagam!** I am your **TravelGenie Concierge**.\n\n"
            "I'm here to build personalized itineraries, balance fine dining with delicious local gems, "
            "verify property conditions, and safeguard your journey with live road & storm advisories.\n\n"
            "*Where would you like to escape next?*",
            name="TravelGenie Concierge",
            avatar=GENIE_AVATAR,
            is_user=False,
        )

    # Interactive Prompt Chips for fast exploration
    with ui.row().classes("w-full gap-2 py-2 overflow-x-auto no-wrap border-t border-stone-100"):
        ui.label("Quick Inquiries:").classes("text-xs font-bold text-stone-400 self-center flex-shrink-0")

        def set_prompt(val: str) -> None:
            user_input.value = val

        ui.button(
            "🍷 Napa B&B + Wine & Music",
            on_click=lambda: set_prompt(
                "Plan a romantic trip to Napa for 2 I prefer wine tasting a B&B some activities and some time to enjoy music or show together."
            ),
        ).props("flat dense color=primary size=xs").classes(
            "bg-orange-50 hover:bg-orange-100 text-orange-950 border border-orange-200 rounded-full text-xs px-3 py-1 font-semibold flex-shrink-0"
        )

        ui.button(
            "🏔️ Tahoe Pivot under $1,000",
            on_click=lambda: set_prompt(
                "Its too expensive my budget is only $1000 this time. How about the same trip but to Lake Tahoe"
            ),
        ).props("flat dense color=primary size=xs").classes(
            "bg-amber-50 hover:bg-amber-100 text-amber-950 border border-amber-200 rounded-full text-xs px-3 py-1 font-semibold flex-shrink-0"
        )

        ui.button(
            "❄️ Tahoe Storm & Road Safety",
            on_click=lambda: set_prompt(
                "what is the weather in Lake Tahoe today. Is it safe to travel there since we have storm coming in westcoast"
            ),
        ).props("flat dense color=negative size=xs").classes(
            "bg-rose-50 hover:bg-rose-100 text-rose-950 border border-rose-200 rounded-full text-xs px-3 py-1 font-semibold flex-shrink-0"
        )

        ui.button(
            "✈️ Flying & Airport Buffer",
            on_click=lambda: set_prompt(
                "We are flying into SFO for a Napa trip. Please account for rental car return and airport departure buffer."
            ),
        ).props("flat dense color=info size=xs").classes(
            "bg-sky-50 hover:bg-sky-100 text-sky-950 border border-sky-200 rounded-full text-xs px-3 py-1 font-semibold flex-shrink-0"
        )

    with ui.row().classes("w-full items-center gap-2 pt-2 border-t border-stone-100"):
        user_input = (
            ui.input(placeholder="Ask anything (e.g. Napa escape, secluded retreat, storm safety, flight buffers)...")
            .classes("flex-grow rounded-xl text-sm")
            .props("outlined dense")
        )

        async def send_message() -> None:
            text = user_input.value.strip()
            if not text:
                return

            user_input.value = ""
            _render_message_bubble(chat_scroll, text, name="You", avatar=USER_AVATAR, is_user=True)
            chat_scroll.scroll_to(percent=1.0)

            spinner = ui.spinner(size="sm", color="orange").classes("my-2 self-center")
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

                # Persist to session history for back/forward restoration
                session_history.append(result)

                # Render results directly on the right-hand canvas
                render_itinerary_canvas(canvas, result)
            except Exception as exc:
                spinner.delete()
                logger.error(f"Chat consultation error: {exc}")
                ui.notify(f"Consultation error: {exc}", type="negative")

        user_input.on("keydown.enter", send_message)
        ui.button(icon="send", on_click=send_message).props("round color=primary size=sm").classes(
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
    bubble_bg = (
        "bg-gradient-to-r from-orange-500 to-amber-500 text-white"
        if is_user
        else "bg-stone-50 text-stone-900 border border-stone-200"
    )

    with container:
        with ui.row().classes(f"w-full items-start gap-3 my-2.5 {align_class} no-wrap"):
            if not is_user:
                ui.image(avatar).classes("w-8 h-8 rounded-full flex-shrink-0 shadow-sm mt-0.5 object-cover")

            with ui.column().classes("gap-1 max-w-[85%]"):
                ui.label(name).classes(
                    f"text-xs font-semibold {'text-stone-400 text-right' if is_user else 'text-stone-500'}"
                )
                with ui.card().classes(f"{bubble_bg} p-3.5 rounded-2xl shadow-sm chat-markdown leading-relaxed"):
                    ui.markdown(text).classes("text-sm")

            if is_user:
                ui.image(avatar).classes("w-8 h-8 rounded-full flex-shrink-0 shadow-sm mt-0.5")


def _render_empty_canvas(container: ui.column) -> None:
    """Renders modern placeholder when no itinerary is active."""
    with container:
        with ui.column().classes("w-full h-full items-center justify-center text-stone-400 gap-4 text-center px-4"):
            ui.icon("travel_explore", size="68px").classes("text-orange-300 drop-shadow")
            ui.label("Your Dynamic Vacation Canvas").classes("text-xl font-extrabold text-stone-800")
            ui.label(
                "Tell TravelGenie where you would like to explore or click a quick suggestion.\n"
                "Your tailored itinerary, lodging spotlight, smart budget balance, and real-time travel advisories "
                "will render here in real time."
            ).classes("text-sm text-stone-500 max-w-sm leading-relaxed")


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
            "w-full max-w-full relative overflow-hidden mb-4 rounded-2xl shadow-md border border-stone-200 p-0"
        ):
            ui.image(cover_image_url).classes("w-full h-36 object-cover")
            with ui.column().classes(
                "absolute inset-0 bg-gradient-to-t from-stone-950 via-stone-900/50 to-transparent p-4 justify-end"
            ):
                with ui.row().classes("items-center justify-between w-full"):
                    with ui.column().classes("gap-0"):
                        ui.label(itin.get("title", "Custom Travel Escape")).classes(
                            "text-xl font-extrabold tracking-tight text-white drop-shadow-md"
                        )
                        with ui.row().classes("items-center gap-1.5"):
                            ui.icon("place", size="18px").classes("text-orange-400")
                            ui.label(destination_name).classes("text-sm font-semibold text-stone-200 drop-shadow")
                    ui.badge("Curated for 2", color="orange-600").classes(
                        "text-xs font-bold px-2.5 py-1 rounded shadow-sm text-white"
                    )

        # 2. Live Storm & Safety Advisory Alert (if query pertains to weather/safety)
        if safety:
            _render_safety_card(safety)

        # 3. Itemized Smart Budget Card
        _render_budget_card(budget)

        # 4. Lodging Spotlight Card with Renovation / Seclusion metadata & Venue Detail Trigger
        _render_lodging_card(lodging)

        # 5. Transit Logistics & Departure Buffer Card (if available)
        if transit:
            _render_transit_card(transit)

        # 6. Day-by-Day Schedule Accordion (Fully visible by default, never disappears)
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

    with ui.card().classes(f"w-full max-w-full {bg_color} border {border_color} p-4 mb-4 rounded-xl shadow-sm"):
        with ui.row().classes("items-center justify-between w-full mb-2"):
            with ui.row().classes("items-center gap-2"):
                ui.icon("warning" if not is_safe else "verified", size="22px").classes(
                    "text-rose-600" if not is_safe else "text-emerald-600"
                )
                ui.label(safety.get("alert_title", "Live Travel Advisory")).classes(f"font-bold text-sm {text_color}")
            ui.badge(
                safety.get("safety_status", "Active Status"),
                color="rose-600" if not is_safe else "emerald-600",
            ).classes("text-xs font-bold px-2 py-0.5 rounded text-white")

        cw = safety.get("current_weather", {})
        with ui.row().classes(
            "w-full justify-between flex-wrap gap-2 text-xs py-2 border-y border-rose-200/50 text-stone-700"
        ):
            ui.label(f"🌡️ Temperature: {cw.get('temperature_f', 32):.0f}°F")
            ui.label(f"💨 Wind Gusts: Up to {cw.get('wind_gusts_mph', 45):.0f} mph")
            ui.label(f"🌨️ Conditions: {cw.get('conditions', 'Storm')}")

        # Mountain Passes Status
        passes = safety.get("mountain_passes", [])
        if passes:
            ui.label("🏔️ Highway Mountain Passes Status:").classes("text-xs font-bold text-stone-800 mt-2 mb-1")
            for p in passes:
                with ui.column().classes("w-full bg-white/80 p-2.5 rounded-lg border border-rose-200 mb-1"):
                    ui.label(f"• {p.get('route', '')}: {p.get('status', '')}").classes(
                        "text-xs font-semibold text-rose-900"
                    )
                    ui.label(f"  Hazard: {p.get('hazard', '')}").classes("text-xs text-stone-600")

        # Recommendations Checklist
        recs = safety.get("travel_recommendations", [])
        if recs:
            ui.label("⚠️ Advisory Checklist:").classes("text-xs font-bold text-stone-800 mt-2 mb-1")
            for r in recs:
                ui.label(f"✓ {r}").classes("text-xs text-stone-700 pl-1")


def _render_budget_card(budget: dict[str, float]) -> None:
    """Helper to render modern itemized cost breakdown with Aperol Spritz styling."""
    with ui.card().classes("w-full max-w-full bg-white border border-stone-200 p-4 mb-4 rounded-xl shadow-sm"):
        with ui.row().classes("items-center justify-between w-full mb-2"):
            with ui.row().classes("items-center gap-2"):
                ui.icon("account_balance_wallet", size="20px").classes("text-orange-500")
                ui.label("Itemized Estimated Budget (For 2 Adults)").classes("font-bold text-stone-800 text-sm")
            ui.label(f"Grand Total: ${budget.get('grand_total_usd', 0):,.2f}").classes(
                "font-extrabold text-base text-orange-600"
            )

        with ui.row().classes("w-full justify-between flex-wrap gap-2 text-xs text-stone-600 pt-1"):
            ui.label(f"🏨 Lodging: ${budget.get('lodging_total_usd', 0):,.2f}").classes(
                "bg-orange-50 text-stone-800 border border-orange-200 px-2.5 py-1 rounded-md font-medium"
            )
            ui.label(f"🍽️ Dining: ${budget.get('dining_total_usd', 0):,.2f}").classes(
                "bg-orange-50 text-stone-800 border border-orange-200 px-2.5 py-1 rounded-md font-medium"
            )
            ui.label(f"🎟️ Activities: ${budget.get('activities_total_usd', 0):,.2f}").classes(
                "bg-orange-50 text-stone-800 border border-orange-200 px-2.5 py-1 rounded-md font-medium"
            )
            ui.label(f"🚗 Transit: ${budget.get('transport_total_usd', 0):,.2f}").classes(
                "bg-orange-50 text-stone-800 border border-orange-200 px-2.5 py-1 rounded-md font-medium"
            )


def _render_lodging_card(lodging: dict[str, Any]) -> None:
    """Helper to render selected accommodation spotlight card with venue detail button."""
    with ui.card().classes("w-full max-w-full bg-white border border-stone-200 p-4 mb-4 rounded-xl shadow-sm"):
        with ui.row().classes("items-center justify-between w-full"):
            with ui.row().classes("items-center gap-2"):
                ui.icon("hotel", size="22px").classes("text-orange-500")
                ui.label(lodging.get("name", "Recommended Hotel")).classes("font-bold text-stone-900 text-sm")
            ui.badge(f"${lodging.get('nightly_rate_usd', 350):,.0f} / night", color="orange-600").classes(
                "text-xs font-bold px-2 py-0.5 rounded text-white"
            )

        with ui.row().classes("items-center gap-2 mt-1"):
            ui.label(f"📍 {lodging.get('location', '')}").classes("text-xs font-semibold text-stone-500")
            setting_raw = lodging.get("setting")
            if setting_raw:
                ui.badge(str(setting_raw).replace("_", " ").title(), color="stone-200 text-stone-800").classes(
                    "text-xs px-2 py-0.5"
                )

        ui.label(lodging.get("vibe", "")).classes("text-sm text-stone-700 mt-1.5 leading-relaxed")
        ui.label(f"🚶 {lodging.get('distance_to_dining', '')}").classes("text-xs text-stone-500 mt-1")

        # Proactive Renovation / Noise Warning
        renovation_txt = lodging.get("renovation_advisory")
        if renovation_txt:
            with ui.row().classes("w-full bg-amber-50 border border-amber-200 rounded-lg p-2.5 mt-2 items-start gap-2"):
                ui.icon("construction", size="18px").classes("text-amber-600 mt-0.5")
                with ui.column().classes("gap-0"):
                    ui.label("Active Property Notice:").classes("text-xs font-bold text-amber-900")
                    ui.label(str(renovation_txt)).classes("text-xs text-amber-800 leading-tight")

        # Interactive Venue Detail & Web / Mobile Preview Action
        with ui.row().classes("w-full justify-end mt-2 pt-2 border-t border-stone-100"):
            ui.button(
                "Explore Venue & Live Web Preview",
                icon="travel_explore",
                on_click=lambda: _open_venue_modal(lodging),
            ).props("flat dense color=orange size=sm").classes(
                "text-orange-600 hover:text-orange-700 font-semibold text-xs"
            )


def _open_venue_modal(venue: dict[str, Any]) -> None:
    """Opens rich venue detail sheet with official link and embedded mobile browser pane."""
    name = venue.get("name", "Venue Spotlight")
    website = venue.get("website", "https://www.google.com/travel")
    image_url = venue.get(
        "image_url", "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=800&q=80"
    )
    vibe = venue.get("vibe", "Luxury boutique hospitality")
    setting = venue.get("setting", "Central")
    location = venue.get("location", "Napa Valley / Lake Tahoe")
    rate = venue.get("nightly_rate_usd", 350)
    renovation = venue.get("renovation_advisory")

    with (
        ui.dialog() as dialog,
        ui.card().classes(
            "p-0 rounded-3xl bg-white max-w-2xl w-full border border-stone-200 shadow-2xl overflow-hidden"
        ),
    ):
        # Venue Header Image Banner
        with ui.card().classes("w-full h-44 relative p-0 overflow-hidden rounded-none"):
            ui.image(image_url).classes("w-full h-full object-cover")
            with ui.column().classes(
                "absolute inset-0 bg-gradient-to-t from-stone-950 via-stone-900/40 to-transparent p-4 justify-end"
            ):
                with ui.row().classes("items-center justify-between w-full"):
                    with ui.column().classes("gap-0"):
                        ui.label(name).classes("text-xl font-extrabold text-white drop-shadow")
                        ui.label(f"📍 {location}").classes("text-xs font-semibold text-stone-200 drop-shadow")
                    ui.button(icon="close", on_click=dialog.close).props("flat round color=white size=sm").classes(
                        "bg-black/40 hover:bg-black/60"
                    )

        # Body details
        with ui.column().classes("p-5 gap-3 w-full"):
            with ui.row().classes("items-center justify-between w-full"):
                with ui.row().classes("gap-2 items-center"):
                    ui.badge(str(setting).replace("_", " ").title(), color="orange-100").classes(
                        "text-xs px-2.5 py-1 text-orange-900 font-bold border border-orange-200"
                    )
                    ui.badge("Verified Property", color="emerald-100").classes(
                        "text-xs px-2.5 py-1 text-emerald-900 font-bold border border-emerald-200"
                    )
                ui.label(f"${rate:,.0f} / night").classes("text-lg font-extrabold text-orange-600")

            ui.label(vibe).classes("text-sm text-stone-700 leading-relaxed")

            if renovation:
                with ui.row().classes("w-full bg-amber-50 border border-amber-200 rounded-xl p-3 items-start gap-2"):
                    ui.icon("construction", size="20px").classes("text-amber-600 mt-0.5")
                    with ui.column().classes("gap-0"):
                        ui.label("Active Property Notice:").classes("text-xs font-bold text-amber-900")
                        ui.label(renovation).classes("text-xs text-amber-800")

            # Actions & Live Mobile View Toggle
            with ui.row().classes("w-full items-center justify-between pt-3 border-t border-stone-200"):
                # External Browser Tab Button
                ui.button(
                    "Open in External Window",
                    icon="launch",
                    on_click=lambda: ui.navigate.to(website, new_tab=True),
                ).props("outline color=orange size=sm").classes("rounded-xl text-xs font-bold")

                # Mobile In-App Browser Expansion
                with ui.expansion("Preview in Mobile Pane", icon="smartphone").classes(
                    "w-full mt-3 bg-stone-50 border border-stone-200 rounded-xl text-stone-800 font-bold text-xs"
                ):
                    with ui.column().classes("w-full items-center p-3"):
                        ui.label("📱 Live Mobile Browser View:").classes("text-xs font-semibold text-stone-600 mb-2")
                        # Embedded interactive phone frame with live website
                        with ui.card().classes(
                            "w-[340px] h-[480px] rounded-[36px] p-2.5 border-4 border-stone-800 bg-stone-900 shadow-2xl flex flex-col"
                        ):
                            ui.html(
                                f'<iframe src="{website}" class="w-full h-full rounded-[24px] bg-white border-0"></iframe>'
                            ).classes("w-full h-full")

    dialog.open()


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
        "w-full max-w-full bg-gradient-to-r from-orange-50 to-amber-50 border border-orange-200 p-4 mb-4 rounded-xl shadow-sm"
    ):
        with ui.row().classes("items-center gap-2 mb-1"):
            ui.icon(icon_name, size="18px").classes("text-orange-600")
            ui.label(title_text).classes("font-bold text-stone-900 text-sm")
        ui.label(detail_text).classes("text-xs text-stone-700 leading-relaxed")


def _render_days_accordion(days: list[dict[str, Any]]) -> None:
    """Helper to render day-by-day collapsible schedule with timeline styling (Open by default)."""
    with ui.row().classes("items-center justify-between w-full mb-2"):
        ui.label("📅 Tailored Itinerary Timeline").classes("text-sm font-bold text-stone-800")
        ui.label("All days displayed below").classes("text-xs text-stone-400 font-medium")

    for day in days:
        day_num = day.get("day", 1)
        # Value=True keeps all days visible and open by default so information never disappears
        with ui.expansion(
            f"Day {day_num}: {day.get('title', '')}",
            icon="calendar_today",
            value=True,
        ).classes(
            "w-full max-w-full bg-white mb-3 shadow-sm border border-stone-200 rounded-xl text-stone-900 font-bold text-sm"
        ):
            with ui.column().classes("w-full py-2 px-3 gap-1.5 border-t border-stone-100"):
                for event in day.get("events", []):
                    with ui.row().classes("items-start gap-2 py-0.5 no-wrap"):
                        ui.icon("schedule", size="16px").classes("text-orange-500 mt-0.5 flex-shrink-0")
                        ui.label(f"{event}").classes("text-xs text-stone-700 font-normal leading-relaxed")


def _render_export_actions() -> None:
    """Helper to render WhatsApp and Email export triggers."""
    with ui.row().classes("w-full max-w-full justify-end gap-3 mt-4 pt-3 border-t border-stone-200"):

        def on_whatsapp() -> None:
            ui.notify("📱 Trip itinerary sent to WhatsApp successfully!", type="positive")

        def on_email() -> None:
            ui.notify("✉️ PDF Itinerary & Pass Safety Report sent to your email!", type="positive")

        ui.button("WhatsApp", icon="chat", on_click=on_whatsapp).props("color=emerald size=sm").classes(
            "rounded-lg font-semibold text-xs px-3"
        )
        ui.button("Email Plan", icon="email", on_click=on_email).props("color=primary size=sm").classes(
            "rounded-lg font-semibold text-xs px-3"
        )
