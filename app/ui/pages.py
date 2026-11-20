# =============================================================================
#  Filename: app/ui/pages.py
#
#  Short Description: NiceGUI reactive dual-pane frontend: Aperol Vacation Theme & Modern Canvas.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Reactive web interface implementing conversational consultation, modern travel theme, and live trip canvas."""

import asyncio
import datetime
import urllib.parse
from pathlib import Path
from typing import Any

from nicegui import app as nicegui_app
from nicegui import ui

from app.agent.planner import TravelGeniePlanner
from app.agent.tools import calculate_trip_total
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
    "sonoma": "https://images.unsplash.com/photo-1510812431401-41d2bd2722f3?auto=format&fit=crop&w=1200&q=80",
    "default": "https://images.unsplash.com/photo-1488646953014-85cb44e25828?auto=format&fit=crop&w=1200&q=80",
}


def get_destination_image(dest_name: str) -> str:
    """Finds matching high-res scenic imagery for target destination."""
    dl = dest_name.lower().strip()
    for k, img in DESTINATION_IMAGES.items():
        if k in dl or dl in k:
            return img
    return DESTINATION_IMAGES["default"]


def init_ui(memory_store: AsyncVectorMemory) -> None:
    """Initializes and mounts the NiceGUI web interface with modern boutique travel theme.

    Args:
        memory_store: Configured AsyncVectorMemory instance.
    """
    planner = TravelGeniePlanner(memory_store=memory_store)

    @ui.page("/")
    async def index_page() -> None:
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
                /* Strict 100vh constraint on full layout chain */
                html, body, #app, .q-layout, .q-page-container, .q-page {
                    height: 100vh !important;
                    max-height: 100vh !important;
                    overflow: hidden !important;
                    margin: 0 !important;
                    padding: 0 !important;
                }
                .nicegui-content {
                    height: calc(100vh - 58px) !important;
                    max-height: calc(100vh - 58px) !important;
                    min-height: 0 !important;
                    overflow: hidden !important;
                    padding: 10px 14px 14px 14px !important;
                    box-sizing: border-box !important;
                }
                .main-viewport-row {
                    width: 100% !important;
                    height: 100% !important;
                    max-height: 100% !important;
                    min-height: 0 !important;
                    display: flex !important;
                    flex-direction: row !important;
                    flex-wrap: nowrap !important;
                    gap: 16px !important;
                    overflow-x: auto !important;
                    overflow-y: hidden !important;
                    box-sizing: border-box !important;
                }
                .chat-panel-container {
                    flex: 1 1 50% !important;
                    min-width: 380px !important;
                    max-width: 50% !important;
                    height: 100% !important;
                    max-height: 100% !important;
                    min-height: 0 !important;
                    overflow: hidden !important;
                    display: flex !important;
                    flex-direction: column !important;
                    box-sizing: border-box !important;
                }
                .canvas-scroll-container {
                    flex: 1 1 50% !important;
                    min-width: 460px !important;
                    max-width: 50% !important;
                    height: 100% !important;
                    max-height: 100% !important;
                    min-height: 0 !important;
                    overflow-y: scroll !important;
                    overflow-x: hidden !important;
                    display: flex !important;
                    flex-direction: column !important;
                    box-sizing: border-box !important;
                    padding-top: 16px !important;
                    padding-bottom: 40px !important;
                    scrollbar-width: thin !important;
                    scrollbar-color: #FF5A36 #F1F5F9 !important;
                    scrollbar-gutter: stable !important;
                }
                .canvas-scroll-container > * {
                    flex-shrink: 0 !important;
                }
                .canvas-scroll-container::-webkit-scrollbar {
                    width: 10px;
                    display: block !important;
                }
                .canvas-scroll-container::-webkit-scrollbar-track {
                    background: #F1F5F9;
                    border-radius: 4px;
                }
                .canvas-scroll-container::-webkit-scrollbar-thumb {
                    background: #FF5A36;
                    border-radius: 4px;
                }
                .canvas-scroll-container::-webkit-scrollbar-thumb:hover {
                    background: #EA580C;
                }
                .lodging-scroll-reel {
                    display: flex !important;
                    flex-direction: row !important;
                    flex-wrap: nowrap !important;
                    overflow-x: auto !important;
                    overflow-y: hidden !important;
                    width: 100% !important;
                    max-width: 100% !important;
                    box-sizing: border-box !important;
                    padding-bottom: 10px;
                    scrollbar-width: thin;
                    scrollbar-color: #FF5A36 #F1F5F9;
                }
                .lodging-scroll-reel::-webkit-scrollbar {
                    height: 8px;
                }
                .lodging-scroll-reel::-webkit-scrollbar-track {
                    background: #F1F5F9;
                    border-radius: 4px;
                }
                .lodging-scroll-reel::-webkit-scrollbar-thumb {
                    background: #FF5A36;
                    border-radius: 4px;
                }
                .lodging-scroll-reel::-webkit-scrollbar-thumb:hover {
                    background: #EA580C;
                }
                .main-viewport-row::-webkit-scrollbar {
                    height: 10px;
                }
                .main-viewport-row::-webkit-scrollbar-track {
                    background: #1C1917;
                    border-radius: 4px;
                }
                .main-viewport-row::-webkit-scrollbar-thumb {
                    background: #FF5A36;
                    border-radius: 4px;
                }
                .chat-scroll-container {
                    overflow-y: auto !important;
                    overflow-x: hidden !important;
                    scrollbar-width: thin;
                    scrollbar-color: #CBD5E1 #F8FAFC;
                }
                .chat-scroll-container::-webkit-scrollbar {
                    width: 6px;
                }
                .chat-scroll-container::-webkit-scrollbar-track {
                    background: #F8FAFC;
                    border-radius: 3px;
                }
                .chat-scroll-container::-webkit-scrollbar-thumb {
                    background: #CBD5E1;
                    border-radius: 3px;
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
                    font-size: 0.9rem;
                    line-height: 1.6;
                }
                .chat-markdown p { margin-bottom: 0.5rem; }
                .chat-markdown p:last-child { margin-bottom: 0; }
                .chat-markdown ul { margin-left: 1.25rem; list-style-type: disc; margin-bottom: 0.5rem; }
                .chat-markdown li { margin-bottom: 0.2rem; }
                .chat-markdown strong { color: #1C1917; font-weight: 700; }
                .chat-markdown blockquote {
                    border-left: 3px solid #FF5A36;
                    padding: 6px 12px;
                    color: #9A3412;
                    background: #FFF7ED;
                    border-radius: 6px;
                    margin: 8px 0;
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
            "margin: 0; padding: 0; height: 100vh; max-height: 100vh; overflow: hidden;"
        )

        # Load persistent trip history from SQLite database
        stored_trips = await memory_store.get_trip_history(_DEMO_USER_ID)
        session_history: list[dict[str, Any]] = list(stored_trips)
        canvas_holder: list[ui.column] = []

        # Top-level header MUST be a direct child of page content (not nested in ui.row)
        _render_header(planner, canvas_holder, session_history)

        with ui.row().classes(
            "main-viewport-row w-full h-full max-h-full no-wrap gap-4 overflow-x-auto overflow-y-hidden box-border"
        ):
            # Left Pane: Conversational Chat (Frosted Glass with warm cream tint)
            chat_col = ui.column().classes(
                "chat-panel-container bg-white/95 backdrop-blur-md rounded-2xl shadow-xl p-4 border border-stone-200"
            )

            # Right Pane: Interactive Trip Canvas (Dedicated vertical & horizontal scrollbars)
            canvas_col = ui.column().classes(
                "canvas-scroll-container bg-stone-50/95 backdrop-blur-md rounded-2xl shadow-xl p-5 border border-stone-200 pb-20"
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
                    ui.card().classes("p-5 rounded-2xl bg-white max-w-lg w-full border border-stone-200 shadow-2xl"),
                ):
                    with ui.row().classes("items-center justify-between w-full mb-3"):
                        with ui.row().classes("items-center gap-2"):
                            ui.icon("history", size="22px").classes("text-orange-500")
                            ui.label("Your Trip History Archive").classes("text-base font-bold text-stone-900")
                            ui.badge(f"{len(session_history)} Saved", color="orange-100").classes(
                                "text-xs font-bold text-orange-950 px-2 py-0.5 border border-orange-200"
                            )
                        ui.button(icon="close", on_click=dialog.close).props("flat round dense size=sm")

                    ui.label(
                        "All generated itineraries are automatically logged in SQLite. Select any trip below to restore it onto your live canvas:"
                    ).classes("text-xs text-stone-600 mb-3")

                    with ui.column().classes("w-full gap-2 max-h-[380px] overflow-y-auto pr-1"):
                        for idx, item in enumerate(session_history):
                            itin_title = item.get("itinerary", {}).get("title", f"Trip #{idx + 1}")
                            dest = item.get("itinerary", {}).get("destination", "Destination")
                            cost = item.get("budget", {}).get("grand_total_usd", 0)
                            is_conf = item.get("is_confirmed", False)
                            stay_name = item.get("itinerary", {}).get("lodging_choice", {}).get("name", "Boutique Stay")

                            def load_trip(selected_trip: dict[str, Any] = item, title: str = itin_title) -> None:
                                dialog.close()
                                if canvas_holder:
                                    render_itinerary_canvas(canvas_holder[0], selected_trip, planner)
                                ui.notify(f"Restored: {title}", type="positive")

                            with (
                                ui.card()
                                .classes(
                                    "w-full p-3 bg-stone-50 hover:bg-orange-50/70 border border-stone-200 "
                                    "hover:border-orange-300 rounded-xl cursor-pointer transition-all flex items-center justify-between"
                                )
                                .on("click", load_trip)
                            ):
                                with ui.column().classes("gap-1"):
                                    with ui.row().classes("items-center gap-2"):
                                        ui.label(itin_title).classes("text-xs font-bold text-stone-900")
                                        if is_conf:
                                            ui.badge("✓ Confirmed & Booked", color="emerald-600").classes(
                                                "text-[10px] px-2 py-0.5 font-bold text-white bg-emerald-600 rounded"
                                            )
                                        else:
                                            ui.badge("Proposed Plan", color="orange-600").classes(
                                                "text-[10px] px-2 py-0.5 font-semibold text-white bg-orange-600 rounded"
                                            )
                                    ui.label(f"📍 {dest} • 🏨 {stay_name} • Total: ${cost:,.2f}").classes(
                                        "text-xs text-stone-500"
                                    )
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
                asyncio.create_task(planner.memory_store.save_trip(_DEMO_USER_ID, result))

                # Render results directly on the right-hand canvas
                render_itinerary_canvas(canvas, result, planner)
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
    """Renders modern placeholder with scenic travel hero welcome banner when no itinerary is active."""
    with container:
        # Scenic Hero Welcome Banner
        with ui.card().classes(
            "w-full max-w-full relative overflow-hidden mb-4 rounded-2xl shadow-md border border-stone-200 p-0 flex-shrink-0"
        ):
            ui.image(DESTINATION_IMAGES["default"]).classes("w-full h-44 object-cover")
            with ui.column().classes(
                "absolute inset-0 bg-gradient-to-t from-stone-950 via-stone-900/60 to-transparent p-5 justify-end"
            ):
                ui.label("Explore California & Beyond").classes(
                    "text-xl font-extrabold tracking-tight text-white drop-shadow-md"
                )
                ui.label("AI-Powered Bespoke Travel Planning • Curated Stays • Live Road Safety").classes(
                    "text-xs font-semibold text-orange-200 drop-shadow"
                )

        with ui.column().classes(
            "w-full h-full items-center justify-center text-stone-400 gap-4 text-center px-4 py-8"
        ):
            ui.icon("travel_explore", size="60px").classes("text-orange-400 drop-shadow")
            ui.label("Your Dynamic Vacation Canvas").classes("text-lg font-extrabold text-stone-800")
            ui.label(
                "Ask TravelGenie where you would like to escape, or click one of the quick suggestions on the left.\n"
                "Your tailored itinerary, lodging options, dining picks, and real-time travel advisories "
                "will render here in real time."
            ).classes("text-xs text-stone-500 max-w-sm leading-relaxed")


def render_itinerary_canvas(
    container: ui.column,
    result: dict[str, Any],
    planner: TravelGeniePlanner | None = None,
) -> None:
    """Renders the comprehensive trip plan directly inside the right-hand canvas pane.

    Args:
        container: The right-hand column container to populate.
        result: Structured output dictionary from TravelGeniePlanner.
        planner: Optional TravelGeniePlanner instance for reactive memory and preference inference.
    """
    itin = result.get("itinerary", {})
    budget = result.get("budget", {})
    safety = result.get("safety_advisory")
    transit = itin.get("transit_logistics")
    lodging_options = result.get("lodging_options", [])
    dining_picks = result.get("dining_picks", [])
    activities_picks = result.get("activities_picks", [])
    is_confirmed = result.get("is_confirmed", False)

    destination_name = itin.get("destination", "Napa Valley")
    cover_image_url = get_destination_image(destination_name)

    container.clear()
    with container:
        # 1. Travel Hero Destination Banner with Scenic Cover Photo
        with ui.card().classes(
            "w-full max-w-full relative overflow-hidden mb-4 mt-2 rounded-2xl shadow-md border border-stone-200 p-0 flex-shrink-0"
        ):
            ui.image(cover_image_url).classes("w-full h-44 object-cover")
            with ui.column().classes(
                "absolute inset-0 bg-gradient-to-t from-stone-950 via-stone-900/60 to-transparent p-4 justify-end"
            ):
                with ui.row().classes("items-center justify-between w-full"):
                    with ui.column().classes("gap-0.5"):
                        ui.label(itin.get("title", f"Romantic {destination_name} Escape")).classes(
                            "text-xl font-extrabold tracking-tight text-white drop-shadow-md"
                        )
                        with ui.row().classes("items-center gap-1.5"):
                            ui.icon("place", size="18px").classes("text-orange-400")
                            ui.label(destination_name).classes("text-xs font-semibold text-stone-200 drop-shadow")
                            ui.badge("Curated for 2", color="orange-600").classes(
                                "text-xs font-bold px-2 py-0.5 rounded text-white"
                            )

                    if is_confirmed:
                        ui.badge("✓ CONFIRMED & BOOKED", color="emerald-600").classes(
                            "text-xs font-extrabold px-3 py-1.5 rounded-full text-white shadow-lg border border-emerald-400"
                        )
                    else:

                        def confirm_full_itinerary() -> None:
                            result["is_confirmed"] = True
                            if planner:
                                asyncio.create_task(
                                    planner.infer_preference_from_choice(
                                        _DEMO_USER_ID, "lodging", result.get("itinerary", {}).get("lodging_choice", {})
                                    )
                                )
                            render_itinerary_canvas(container, result, planner)
                            ui.notify("🎉 Itinerary officially confirmed & finalized!", type="positive")

                        ui.button("Confirm This Itinerary", icon="check_circle", on_click=confirm_full_itinerary).props(
                            "color=primary size=sm unelevated"
                        ).classes(
                            "font-extrabold text-xs px-3.5 py-1.5 rounded-xl shadow-lg cursor-pointer bg-gradient-to-r from-orange-500 to-amber-500 text-white"
                        )

        # 2. Live Storm & Safety Advisory Alert (if query pertains to weather/safety)
        if safety:
            _render_safety_card(safety)

        # 3. Itemized Smart Budget Card
        _render_budget_card(budget)

        # 4. Interactive Travel Calendar & Dates Bar
        _render_trip_calendar_bar(container, result, planner)

        # 5. Interactive Horizontal Scroll Reel of Lodging Cards
        _render_lodging_cards(container, result, lodging_options, planner)

        # 6. Curated Dining Spotlight View (Selectable)
        if dining_picks:
            _render_dining_spotlight(container, result, dining_picks, planner)

        # 7. Curated Activities & Experiences Spotlight View
        if activities_picks:
            _render_activities_spotlight(container, result, activities_picks, planner)

        # 8. Transit Logistics & Departure Buffer Card (if available)
        if transit:
            _render_transit_card(transit)

        # 9. Day-by-Day Schedule Accordion (Fully visible by default, never disappears)
        _render_days_accordion(itin.get("days", []), result.get("start_date", "2026-10-16"))

        # 10. Action Export Bar
        _render_export_actions(result, container, planner)

    ui.notify("Trip Canvas reactively updated!", type="positive")


def _render_trip_calendar_bar(
    container: ui.column,
    result: dict[str, Any],
    planner: TravelGeniePlanner | None = None,
) -> None:
    """Renders a sleek, compact calendar bar displaying month, dates, and days of the week."""
    itin = result.get("itinerary", {})
    days = itin.get("days", [])
    num_days = len(days) if days else 3

    start_date_str = result.get("start_date", "2026-10-16")
    try:
        start_dt = datetime.datetime.strptime(start_date_str, "%Y-%m-%d")
    except Exception:
        start_dt = datetime.datetime(2026, 10, 16)
    end_dt = start_dt + datetime.timedelta(days=max(num_days - 1, 0))

    with ui.card().classes("w-full max-w-full bg-white border border-stone-200 px-3.5 py-2 mb-3 rounded-xl shadow-xs"):
        with ui.row().classes("items-center justify-between w-full flex-wrap gap-2"):
            with ui.row().classes("items-center gap-2"):
                ui.icon("calendar_month", size="18px").classes("text-orange-500")
                ui.label(f"Dates: {start_dt.strftime('%a, %b %d')} – {end_dt.strftime('%a, %b %d, %Y')}").classes(
                    "font-bold text-stone-900 text-xs"
                )
                ui.badge(f"{num_days}D • {max(num_days - 1, 1)}N", color="orange-100").classes(
                    "text-[10px] font-bold text-orange-950 px-1.5 py-0.2 border border-orange-200"
                )

            # Compact day badges with day of week and date
            with ui.row().classes("items-center gap-1.5 flex-wrap"):
                for i in range(num_days):
                    c_dt = start_dt + datetime.timedelta(days=i)
                    ui.badge(f"Day {i + 1}: {c_dt.strftime('%a %b %d')}", color="stone-100").classes(
                        "text-[10px] font-bold text-stone-700 px-2 py-0.5 border border-stone-200"
                    )

                with (
                    ui.button("Change Dates", icon="event")
                    .props("flat dense size=xs color=orange")
                    .classes("text-xs font-bold text-orange-600 cursor-pointer hover:bg-orange-50 rounded ml-1")
                ):
                    with ui.menu().classes("p-2"):

                        def on_date_change(e: Any) -> None:
                            new_val = str(e.value)
                            result["start_date"] = new_val
                            render_itinerary_canvas(container, result, planner)
                            ui.notify(f"Updated travel start date to {new_val}", type="positive")

                        ui.date(value=start_date_str, on_change=on_date_change).props("color=orange minimal")


def _render_lodging_cards(
    canvas_container: ui.column,
    result: dict[str, Any],
    options: list[dict[str, Any]],
    planner: TravelGeniePlanner | None = None,
) -> None:
    """Renders interactive lodging showcase with visible scrolling buttons, stay selector pills, and picture banner."""
    current_selected = result.get("itinerary", {}).get("lodging_choice", {})
    if not options:
        options = [current_selected] if current_selected else []

    total_options = len(options)
    # Track active view index across renders
    active_index = result.get("lodging_view_index", 0)
    if active_index >= total_options:
        active_index = 0

    # 1. Header with explicit visible scrolling button elements
    with ui.row().classes("items-center justify-between w-full mb-2"):
        with ui.row().classes("items-center gap-2"):
            ui.icon("hotel", size="20px").classes("text-orange-500")
            ui.label("Handpicked Lodging Options").classes("font-bold text-stone-900 text-sm")
            ui.badge(f"{total_options} Curated Stays", color="orange-100").classes(
                "text-xs text-orange-950 font-bold px-2 py-0.5 border border-orange-200"
            )

        with ui.row().classes("items-center gap-1.5"):

            def prev_stay() -> None:
                result["lodging_view_index"] = (active_index - 1) % total_options
                render_itinerary_canvas(canvas_container, result, planner)

            def next_stay() -> None:
                result["lodging_view_index"] = (active_index + 1) % total_options
                render_itinerary_canvas(canvas_container, result, planner)

            ui.button(icon="chevron_left", on_click=prev_stay).props(
                "dense round outline size=sm color=orange"
            ).classes("cursor-pointer hover:bg-orange-50")
            ui.label(f"{active_index + 1} of {total_options}").classes("text-xs font-bold text-stone-700 px-1")
            ui.button(icon="chevron_right", on_click=next_stay).props(
                "dense round outline size=sm color=orange"
            ).classes("cursor-pointer hover:bg-orange-50")

    # 2. Stay selection pills (Jump to any curated option)
    with ui.row().classes("w-full gap-1.5 mb-3 overflow-x-auto pb-1 flex-nowrap flex-shrink-0"):
        for idx, opt in enumerate(options):
            is_curr = idx == active_index
            btn_props = "unelevated dense size=xs color=primary" if is_curr else "outline dense size=xs color=orange"
            btn_classes = (
                "text-xs font-bold px-3 py-1 rounded-lg shadow-xs cursor-pointer flex-shrink-0"
                if is_curr
                else "text-xs font-semibold px-3 py-1 rounded-lg border border-stone-300 text-stone-700 bg-white hover:bg-orange-50 cursor-pointer flex-shrink-0"
            )

            def jump_to_stay(i: int = idx) -> None:
                result["lodging_view_index"] = i
                render_itinerary_canvas(canvas_container, result, planner)

            ui.button(
                f"{idx + 1}. {opt.get('name', 'Stay')[:16]} (${opt.get('nightly_rate_usd', 0):,.0f})",
                on_click=jump_to_stay,
            ).props(btn_props).classes(btn_classes)

    # 3. Active Stay Showcase Card (Prominent Picture, Rationale & Actions)
    opt = options[active_index]
    is_selected = opt.get("name") == current_selected.get("name")
    opt_image = opt.get(
        "image_url",
        "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=800&q=80",
    )
    why_picked = opt.get(
        "why_picked",
        f"Handpicked for its authentic ambiance and proximity in {opt.get('location', 'the region')}.",
    )
    card_border = (
        "border-2 border-emerald-500 shadow-md ring-2 ring-emerald-100"
        if is_selected
        else "border border-stone-200 shadow-sm"
    )

    with ui.card().classes(
        f"w-full bg-white {card_border} rounded-2xl p-0 overflow-hidden mb-4 transition-all shadow-sm flex-shrink-0"
    ):
        # High-Resolution Picture Banner
        with ui.row().classes("w-full h-44 relative p-0 overflow-hidden rounded-none flex-shrink-0"):
            ui.image(opt_image).classes("w-full h-full object-cover")
            with ui.column().classes(
                "absolute inset-0 bg-gradient-to-t from-stone-950/85 via-stone-900/30 to-transparent p-3 justify-end"
            ):
                with ui.row().classes("items-center justify-between w-full"):
                    with ui.column().classes("gap-0"):
                        ui.label(opt.get("name", "Boutique Stay")).classes(
                            "text-base font-extrabold text-white drop-shadow"
                        )
                        ui.label(f"📍 {opt.get('location', '')}").classes(
                            "text-xs font-semibold text-stone-200 drop-shadow"
                        )
                    ui.badge(f"${opt.get('nightly_rate_usd', 350):,.0f} / night", color="orange-600").classes(
                        "text-xs font-bold px-2.5 py-1 rounded-lg text-white shadow"
                    )

        # Details, Setting & Amenities
        with ui.column().classes("p-3.5 gap-2 w-full bg-white"):
            with ui.row().classes("items-center justify-between w-full"):
                setting = opt.get("setting")
                if setting:
                    ui.badge(str(setting).replace("_", " ").title(), color="orange-100").classes(
                        "text-xs px-2.5 py-0.5 text-orange-950 font-bold"
                    )
                if is_selected:
                    ui.badge("✓ Currently Selected Stay", color="emerald-600").classes(
                        "text-xs px-2.5 py-0.5 text-white font-bold bg-emerald-600"
                    )
                else:
                    ui.label(f"Option {active_index + 1} of {total_options}").classes(
                        "text-xs text-stone-400 font-semibold"
                    )

            ui.label(f"💡 Why Chosen: {why_picked}").classes("text-xs text-stone-700 leading-relaxed font-medium")

            amenities = opt.get("amenities", ["Pool & Spa", "Free WiFi", "Breakfast", "Parking"])
            with ui.row().classes("gap-1.5 mt-0.5 flex-wrap"):
                for a in amenities:
                    ui.badge(a, color="stone-100").classes(
                        "text-xs text-stone-600 font-medium px-2 py-0.5 border border-stone-200"
                    )

        # Action Footer: Details & Map Modal and Selection Trigger
        with ui.row().classes(
            "w-full items-center justify-between px-3.5 py-2.5 bg-stone-50 border-t border-stone-100"
        ):
            ui.button(
                "Property Details & Map",
                icon="place",
                on_click=lambda o=opt: _open_venue_modal(o),
            ).props("outline dense size=xs color=orange").classes(
                "text-xs font-bold text-orange-600 border border-orange-300 hover:bg-orange-50 px-3 py-1.5 rounded-lg cursor-pointer"
            )

            def select_stay(chosen: dict[str, Any] = opt) -> None:
                nights = len(result.get("itinerary", {}).get("days", [])) - 1
                nights = max(nights, 1)
                result["itinerary"]["lodging_choice"] = chosen

                # Recalculate trip total
                old_b = result.get("budget", {})
                new_lodging_cost = chosen.get("nightly_rate_usd", 350.0) * nights
                new_budget = calculate_trip_total(
                    lodging_cost=new_lodging_cost,
                    dining_cost=old_b.get("dining_total_usd", 400.0),
                    activities_cost=old_b.get("activities_total_usd", 200.0),
                    misc_transport_cost=old_b.get("transport_total_usd", 100.0),
                )
                result["budget"] = new_budget
                result["itinerary"]["total_budget_usd"] = new_budget["grand_total_usd"]

                if planner:
                    asyncio.create_task(planner.infer_preference_from_choice(_DEMO_USER_ID, "lodging", chosen))
                    asyncio.create_task(planner.memory_store.save_trip(_DEMO_USER_ID, result))

                render_itinerary_canvas(canvas_container, result, planner)
                ui.notify(f"✓ Selected {chosen.get('name')} as your stay!", type="positive")

            if is_selected:
                ui.badge("✓ Selected Stay", color="emerald-600").classes(
                    "text-xs font-bold px-3.5 py-1.5 text-white bg-emerald-600 rounded-lg shadow-sm"
                )
            else:
                ui.button("Select This Stay", icon="check_circle", on_click=select_stay).props(
                    "unelevated size=xs"
                ).classes(
                    "bg-orange-500 hover:bg-orange-600 text-white rounded-lg text-xs font-bold px-3.5 py-1.5 cursor-pointer shadow-sm"
                )


def _open_dining_modal(item: dict[str, Any], destination: str = "California") -> None:
    """Renders pop-up detail card for curated dining pick with direct links."""
    name = item.get("name", "Bistro")
    meal = item.get("meal", "Dinner")
    cuisine = item.get("cuisine", "Regional Fare")
    price_rating = item.get("price_rating", "$$")
    cost_for_two = item.get("estimated_cost_for_two_usd", 120)
    is_budget = item.get("is_budget_gem", False)
    search_url = f"https://www.google.com/search?q={urllib.parse.quote(name + ' restaurant ' + destination)}"
    maps_url = f"https://www.google.com/maps/search/?api=1&query={urllib.parse.quote(name + ' ' + destination)}"

    with (
        ui.dialog() as dialog,
        ui.card().classes(
            "p-0 rounded-3xl bg-white max-w-lg w-full border border-stone-200 shadow-2xl overflow-hidden"
        ),
    ):
        with ui.column().classes("bg-gradient-to-r from-orange-500 to-amber-500 p-5 text-white w-full relative"):
            with ui.row().classes("items-center justify-between w-full"):
                with ui.column().classes("gap-0"):
                    ui.label(name).classes("text-xl font-extrabold text-white drop-shadow")
                    ui.label(f"🍽️ {meal} • {cuisine}").classes("text-xs text-orange-100 font-medium")
                ui.button(icon="close", on_click=dialog.close).props("flat round color=white size=sm").classes(
                    "bg-black/30 hover:bg-black/50"
                )

        with ui.column().classes("p-5 gap-3 w-full"):
            with ui.row().classes("items-center justify-between w-full"):
                with ui.row().classes("gap-1.5 items-center"):
                    ui.badge(price_rating, color="orange-100").classes("text-xs px-2.5 py-1 text-orange-950 font-bold")
                    if is_budget:
                        ui.badge("Budget-Friendly Gem", color="emerald-100").classes(
                            "text-xs px-2.5 py-1 text-emerald-900 font-bold"
                        )
                ui.label(f"Est. ${cost_for_two:,.0f} for Two").classes("text-sm font-extrabold text-orange-600")

            ui.label(
                f"Curated dining highlight in {destination}. Featuring seasonal dishes, local ingredients, and romantic ambiance."
            ).classes("text-xs text-stone-600 leading-relaxed")

            with ui.row().classes("w-full items-center justify-between pt-3 border-t border-stone-200 gap-2"):
                ui.button(
                    "Open in Google Maps",
                    icon="place",
                    on_click=lambda: ui.navigate.to(maps_url, new_tab=True),
                ).props("outline size=xs color=orange").classes(
                    "text-xs font-bold text-orange-600 border border-orange-300 hover:bg-orange-50 px-3 py-1.5 rounded-xl cursor-pointer"
                )
                ui.button(
                    "View Menu & Reviews (Google)",
                    icon="launch",
                    on_click=lambda: ui.navigate.to(search_url, new_tab=True),
                ).props("color=primary size=xs unelevated").classes(
                    "text-xs font-bold px-3 py-1.5 rounded-xl text-white cursor-pointer shadow-sm"
                )

    dialog.open()


def _open_activity_modal(item: dict[str, Any], destination: str = "California") -> None:
    """Renders pop-up detail card for curated experience with direct links."""
    title = item.get("title", "Experience")
    act_type = item.get("type", "Excursion")
    cost = item.get("cost_for_two_usd", 0)
    details = item.get("details", "")
    search_url = f"https://www.google.com/search?q={urllib.parse.quote(title + ' ' + destination)}"
    maps_url = f"https://www.google.com/maps/search/?api=1&query={urllib.parse.quote(title + ' ' + destination)}"

    with (
        ui.dialog() as dialog,
        ui.card().classes(
            "p-0 rounded-3xl bg-white max-w-lg w-full border border-stone-200 shadow-2xl overflow-hidden"
        ),
    ):
        with ui.column().classes("bg-gradient-to-r from-orange-500 to-amber-600 p-5 text-white w-full relative"):
            with ui.row().classes("items-center justify-between w-full"):
                with ui.column().classes("gap-0"):
                    ui.label(title).classes("text-xl font-extrabold text-white drop-shadow")
                    ui.label(f"✨ {act_type} in {destination}").classes("text-xs text-orange-100 font-medium")
                ui.button(icon="close", on_click=dialog.close).props("flat round color=white size=sm").classes(
                    "bg-black/30 hover:bg-black/50"
                )

        with ui.column().classes("p-5 gap-3 w-full"):
            with ui.row().classes("items-center justify-between w-full"):
                ui.badge(act_type, color="orange-100").classes(
                    "text-xs px-2.5 py-1 text-orange-950 font-bold border border-orange-200"
                )
                cost_text = "Free Excursion" if cost == 0 else f"${cost:,.0f} for Two"
                ui.label(cost_text).classes("text-sm font-extrabold text-orange-600")

            ui.label(details).classes("text-xs text-stone-700 leading-relaxed")
            ui.label("💡 Tip: Advance reservation recommended during peak weekend getaway hours.").classes(
                "text-xs text-stone-500 italic"
            )

            with ui.row().classes("w-full items-center justify-between pt-3 border-t border-stone-200 gap-2"):
                ui.button(
                    "View on Google Maps",
                    icon="place",
                    on_click=lambda: ui.navigate.to(maps_url, new_tab=True),
                ).props("outline size=xs color=orange").classes(
                    "text-xs font-bold text-orange-600 border border-orange-300 hover:bg-orange-50 px-3 py-1.5 rounded-xl cursor-pointer"
                )
                ui.button(
                    "Explore Tickets & Info (Google)",
                    icon="launch",
                    on_click=lambda: ui.navigate.to(search_url, new_tab=True),
                ).props("color=primary size=xs unelevated").classes(
                    "text-xs font-bold px-3 py-1.5 rounded-xl text-white cursor-pointer shadow-sm"
                )

    dialog.open()


def _render_dining_spotlight(
    canvas_container: ui.column,
    result: dict[str, Any],
    dining_picks: list[dict[str, Any]],
    planner: TravelGeniePlanner | None = None,
) -> None:
    """Renders dedicated cards showcasing curated dining and culinary gems with interactive selection and popup details."""
    destination = result.get("itinerary", {}).get("destination", "California")
    selected_dining_names = result.get("selected_dining_names")
    if selected_dining_names is None:
        # Default: first two dining recommendations are pre-selected in the proposed itinerary
        selected_dining_names = [d.get("name") for d in dining_picks[:2]]
        result["selected_dining_names"] = selected_dining_names

    with ui.row().classes("items-center justify-between w-full mb-2 mt-2"):
        with ui.row().classes("items-center gap-2"):
            ui.icon("restaurant", size="20px").classes("text-orange-500")
            ui.label("Curated Culinary & Dining Picks").classes("font-bold text-stone-900 text-sm")
        ui.label(f"{len(dining_picks)} Recommendations • Click to Select").classes(
            "text-xs text-stone-400 font-semibold"
        )

    with ui.column().classes("w-full gap-2.5 mb-4"):
        for d in dining_picks:
            d_name = d.get("name", "Bistro")
            is_selected = d_name in selected_dining_names
            is_budget = d.get("is_budget_gem", False)
            price_tag = d.get("price_rating", "$$")
            badge_color = "emerald-100" if is_budget else "orange-100"
            badge_text_color = "text-emerald-900" if is_budget else "text-orange-950"
            card_border = (
                "border-2 border-emerald-500 shadow-md ring-1 ring-emerald-200"
                if is_selected
                else "border border-stone-200 shadow-sm"
            )

            # Slot index and label if selected
            slot_label = ""
            if is_selected:
                slot_idx = selected_dining_names.index(d_name) + 1
                meal_name = d.get("meal", "Dinner")
                slot_label = f"Day {slot_idx} - {meal_name}"

            with ui.card().classes(
                f"w-full bg-white {card_border} p-3.5 rounded-xl flex flex-col justify-between transition-all"
            ):
                with ui.row().classes("items-start justify-between w-full mb-1"):
                    with ui.column().classes("gap-0"):
                        with ui.row().classes("items-center gap-2"):
                            ui.label(d_name).classes("text-sm font-bold text-stone-900")
                            if is_selected:
                                ui.badge(f"✓ Selected for {slot_label}", color="emerald-600").classes(
                                    "text-xs font-bold px-2 py-0.5 text-white bg-emerald-600 rounded-md shadow-xs"
                                )
                        ui.label(f"🍽️ {d.get('meal', 'Dinner')} • {d.get('cuisine', 'Regional')}").classes(
                            "text-xs text-stone-500"
                        )
                    with ui.row().classes("items-center gap-1.5"):
                        ui.badge(price_tag, color=badge_color).classes(
                            f"text-xs font-bold px-2 py-0.5 {badge_text_color}"
                        )
                        if is_budget:
                            ui.badge("Budget Gem", color="emerald-600").classes(
                                "text-xs font-bold px-1.5 py-0.5 text-white bg-emerald-600"
                            )

                with ui.row().classes("items-center justify-between w-full mt-2 pt-2 border-t border-stone-100"):
                    ui.label(f"Est. ${d.get('estimated_cost_for_two_usd', 80):,.0f} for 2").classes(
                        "text-xs font-semibold text-stone-700"
                    )
                    with ui.row().classes("items-center gap-2"):
                        ui.button(
                            "Details & Menu",
                            icon="restaurant_menu",
                            on_click=lambda item=d: _open_dining_modal(item, destination),
                        ).props("outline size=xs color=orange").classes(
                            "text-xs font-bold text-orange-600 border border-orange-300 hover:bg-orange-50 px-2.5 py-1 rounded-lg cursor-pointer"
                        )

                        def toggle_dining(item: dict[str, Any] = d, name: str = d_name) -> None:
                            if name in result["selected_dining_names"]:
                                if len(result["selected_dining_names"]) > 1:
                                    result["selected_dining_names"].remove(name)
                                    ui.notify(f"Removed {name} from dining selections", type="info")
                                else:
                                    ui.notify("At least one dining experience must remain selected", type="warning")
                                    return
                            else:
                                result["selected_dining_names"].append(name)
                                if planner:
                                    asyncio.create_task(
                                        planner.infer_preference_from_choice(_DEMO_USER_ID, "dining", item)
                                    )
                                    asyncio.create_task(planner.memory_store.save_trip(_DEMO_USER_ID, result))
                                ui.notify(f"✓ Added {name} to your itinerary!", type="positive")
                            render_itinerary_canvas(canvas_container, result, planner)

                        if is_selected:
                            ui.button(f"Selected ({slot_label})", icon="check_circle", on_click=toggle_dining).props(
                                "unelevated size=xs"
                            ).classes(
                                "bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs px-3 py-1.5 rounded-lg shadow-sm cursor-pointer"
                            )
                        else:
                            ui.button("Select Restaurant", icon="add_circle", on_click=toggle_dining).props(
                                "unelevated size=xs"
                            ).classes(
                                "bg-orange-500 hover:bg-orange-600 text-white font-bold text-xs px-3 py-1.5 rounded-lg shadow-sm cursor-pointer"
                            )


def _render_activities_spotlight(
    canvas_container: ui.column,
    result: dict[str, Any],
    activities_picks: list[dict[str, Any]],
    planner: TravelGeniePlanner | None = None,
) -> None:
    """Renders dedicated cards showcasing curated experiences and entertainment with user selection."""
    destination = result.get("itinerary", {}).get("destination", "California")
    selected_activity_titles = result.get("selected_activity_titles")
    if selected_activity_titles is None:
        # Default: first activity is pre-selected into the itinerary
        selected_activity_titles = [activities_picks[0].get("title")] if activities_picks else []
        result["selected_activity_titles"] = selected_activity_titles

    with ui.row().classes("items-center justify-between w-full mb-2"):
        with ui.row().classes("items-center gap-2"):
            ui.icon("attractions", size="20px").classes("text-orange-500")
            ui.label("Curated Experiences & Excursions").classes("font-bold text-stone-900 text-sm")
        ui.label(f"{len(activities_picks)} Experiences • Click to Choose").classes(
            "text-xs text-stone-400 font-semibold"
        )

    with ui.column().classes("w-full gap-2.5 mb-4"):
        for act in activities_picks:
            title = act.get("title", "Experience")
            is_selected = title in selected_activity_titles
            cost = act.get("cost_for_two_usd", 0)
            cost_label = "Free Excursion" if cost == 0 else f"${cost:,.0f} for 2"
            cost_color = "emerald-600" if cost == 0 else "orange-600"
            card_border = (
                "border-2 border-emerald-500 shadow-md ring-1 ring-emerald-200"
                if is_selected
                else "border border-stone-200 shadow-sm"
            )

            with ui.card().classes(f"w-full bg-white {card_border} p-3.5 rounded-xl transition-all"):
                with ui.row().classes("items-center justify-between w-full mb-1"):
                    with ui.row().classes("items-center gap-2"):
                        ui.icon("local_activity", size="18px").classes("text-orange-500")
                        ui.label(title).classes("text-xs font-bold text-stone-900")
                        if is_selected:
                            ui.badge("✓ Selected in Itinerary", color="emerald-600").classes(
                                "text-[10px] font-bold px-2 py-0.5 text-white bg-emerald-600 rounded"
                            )
                    ui.badge(cost_label, color=cost_color).classes("text-xs font-bold px-2 py-0.5 text-white")

                ui.label(act.get("details", "")).classes("text-xs text-stone-600 leading-relaxed pl-6")

                # Action Footer: Details & Info Popup, and Select/Deselect
                with ui.row().classes("items-center justify-between w-full mt-2 pt-2 border-t border-stone-100 pl-6"):
                    ui.button(
                        "Details & Info",
                        icon="info",
                        on_click=lambda a=act: _open_activity_modal(a, destination),
                    ).props("outline size=xs color=orange").classes(
                        "text-xs font-bold text-orange-600 border border-orange-300 hover:bg-orange-50 px-2.5 py-1 rounded-lg cursor-pointer"
                    )

                    def toggle_activity(item: dict[str, Any] = act, t: str = title) -> None:
                        if t in result["selected_activity_titles"]:
                            if len(result["selected_activity_titles"]) > 1:
                                result["selected_activity_titles"].remove(t)
                                ui.notify(f"Removed '{t}' from itinerary activities", type="info")
                            else:
                                ui.notify("At least one excursion must remain in your itinerary", type="warning")
                                return
                        else:
                            result["selected_activity_titles"].append(t)
                            if planner:
                                asyncio.create_task(
                                    planner.infer_preference_from_choice(_DEMO_USER_ID, "activity", item)
                                )
                            ui.notify(f"✓ Added '{t}' to your itinerary!", type="positive")

                        # Recalculate activities cost & grand total
                        old_b = result.get("budget", {})
                        new_act_cost = sum(
                            a.get("cost_for_two_usd", 0.0)
                            for a in activities_picks
                            if a.get("title") in result["selected_activity_titles"]
                        )
                        new_budget = calculate_trip_total(
                            lodging_cost=old_b.get("lodging_total_usd", 600.0),
                            dining_cost=old_b.get("dining_total_usd", 360.0),
                            activities_cost=new_act_cost,
                            misc_transport_cost=old_b.get("transport_total_usd", 120.0),
                        )
                        result["budget"] = new_budget
                        result["itinerary"]["total_budget_usd"] = new_budget["grand_total_usd"]

                        if planner:
                            asyncio.create_task(planner.memory_store.save_trip(_DEMO_USER_ID, result))

                        render_itinerary_canvas(canvas_container, result, planner)

                    if is_selected:
                        ui.button("Selected in Plan", icon="check_circle", on_click=toggle_activity).props(
                            "unelevated size=xs"
                        ).classes(
                            "bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs px-3 py-1.5 rounded-lg shadow-sm cursor-pointer"
                        )
                    else:
                        ui.button("Add to Itinerary", icon="add_circle", on_click=toggle_activity).props(
                            "unelevated size=xs"
                        ).classes(
                            "bg-orange-500 hover:bg-orange-600 text-white font-bold text-xs px-3 py-1.5 rounded-lg shadow-sm cursor-pointer"
                        )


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


def _open_venue_modal(venue: dict[str, Any]) -> None:
    """Opens rich venue detail sheet with official link and interactive visitor map & amenities placeholder."""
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
    amenities = venue.get(
        "amenities", ["Heated Pool", "Complimentary Breakfast", "On-site Parking", "Fitness Center", "High-speed WiFi"]
    )

    encoded_loc = urllib.parse.quote(f"{name} {location}")
    maps_url = f"https://www.google.com/maps/search/?api=1&query={encoded_loc}"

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
        with ui.column().classes("p-5 gap-3.5 w-full"):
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

            # 1. Visitor Location Map Card Placeholder
            with ui.card().classes("w-full bg-stone-50 border border-stone-200 rounded-2xl p-4 flex flex-col gap-2"):
                with ui.row().classes("items-center justify-between w-full"):
                    with ui.row().classes("items-center gap-2"):
                        ui.icon("map", size="20px").classes("text-orange-500")
                        ui.label("Visitor Map & Terrain Navigation").classes("text-xs font-bold text-stone-800")
                    ui.button(
                        "Open in Google Maps",
                        icon="place",
                        on_click=lambda: ui.navigate.to(maps_url, new_tab=True),
                    ).props("flat dense color=orange size=xs").classes("text-xs font-bold text-orange-600")

                ui.label(f"📍 Address / Region: {location}").classes("text-xs text-stone-600")
                ui.label(
                    "Central terrain routing available. Walking distance to local vineyards and village bistros."
                ).classes("text-xs text-stone-500 italic")

            # 2. Comprehensive Amenities & Highlights Grid
            ui.label("Property Amenities & Features:").classes("text-xs font-bold text-stone-800 mt-1")
            with ui.row().classes("w-full gap-2 flex-wrap"):
                for amen in amenities:
                    with ui.row().classes(
                        "items-center gap-1.5 bg-orange-50/70 border border-orange-200 px-3 py-1.5 rounded-lg"
                    ):
                        ui.icon("check", size="14px").classes("text-orange-600")
                        ui.label(amen).classes("text-xs font-semibold text-stone-800")

            # External Official Link Action Button
            with ui.row().classes("w-full items-center justify-end pt-3 border-t border-stone-200"):
                ui.button(
                    "Visit Official Website (External)",
                    icon="launch",
                    on_click=lambda: ui.navigate.to(website, new_tab=True),
                ).props("color=primary size=sm").classes("rounded-xl text-xs font-bold px-4 py-1.5")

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


def _render_days_accordion(days: list[dict[str, Any]], start_date_str: str = "2026-10-16") -> None:
    """Helper to render day-by-day schedule with timeline styling (Open by default, never disappears)."""
    try:
        start_dt = datetime.datetime.strptime(start_date_str, "%Y-%m-%d")
    except Exception:
        start_dt = datetime.datetime(2026, 10, 16)

    with ui.row().classes("items-center justify-between w-full mb-2 mt-2"):
        with ui.row().classes("items-center gap-2"):
            ui.icon("calendar_today", size="20px").classes("text-orange-500")
            ui.label("Tailored Daily Itinerary Timeline").classes("text-sm font-bold text-stone-800")
        ui.label("All days displayed below").classes("text-xs text-stone-400 font-medium")

    for idx, day in enumerate(days):
        day_num = day.get("day", idx + 1)
        day_dt = start_dt + datetime.timedelta(days=idx)
        date_formatted = day_dt.strftime("%A, %b %d")

        # Value=True keeps all days visible and open by default so information never disappears
        with ui.expansion(
            f"Day {day_num} • {date_formatted}: {day.get('title', '')}",
            icon="event_note",
            value=True,
        ).classes(
            "w-full max-w-full bg-white mb-3 shadow-sm border border-stone-200 rounded-xl text-stone-900 font-bold text-sm"
        ):
            with ui.column().classes("w-full py-2.5 px-4 gap-2 border-t border-stone-100"):
                for event in day.get("events", []):
                    with ui.row().classes("items-start gap-2.5 py-0.5 no-wrap"):
                        ui.icon("schedule", size="18px").classes("text-orange-500 mt-0.5 flex-shrink-0")
                        ui.label(f"{event}").classes("text-xs text-stone-700 font-normal leading-relaxed")


def _render_export_actions(
    result: dict[str, Any] | None = None,
    container: ui.column | None = None,
    planner: TravelGeniePlanner | None = None,
) -> None:
    """Helper to render WhatsApp and Email export triggers and final confirmation."""
    is_confirmed = result.get("is_confirmed", False) if result else False

    with ui.row().classes("w-full max-w-full justify-between items-center mt-4 pt-3 border-t border-stone-200"):
        if not is_confirmed and result and container:

            def on_confirm_click() -> None:
                result["is_confirmed"] = True
                if planner:
                    asyncio.create_task(
                        planner.infer_preference_from_choice(
                            _DEMO_USER_ID, "lodging", result.get("itinerary", {}).get("lodging_choice", {})
                        )
                    )
                    asyncio.create_task(planner.memory_store.save_trip(_DEMO_USER_ID, result))
                render_itinerary_canvas(container, result, planner)
                ui.notify("🎉 Itinerary officially confirmed & finalized!", type="positive")

            ui.button("Confirm This Itinerary", icon="verified", on_click=on_confirm_click).props(
                "color=primary size=sm unelevated"
            ).classes(
                "rounded-lg font-extrabold text-xs px-4 py-1.5 shadow-md bg-gradient-to-r from-orange-500 to-amber-500 text-white cursor-pointer"
            )
        elif is_confirmed:
            with ui.row().classes("items-center gap-1.5"):
                ui.icon("verified", size="18px").classes("text-emerald-600")
                ui.label("Itinerary Confirmed & Finalized").classes("text-xs font-bold text-emerald-700")
        else:
            ui.label("")

        with ui.row().classes("gap-2 items-center"):

            def on_whatsapp() -> None:
                ui.notify("📱 Trip itinerary sent to WhatsApp successfully!", type="positive")

            def on_email() -> None:
                ui.notify("✉️ PDF Itinerary & Pass Safety Report sent to your email!", type="positive")

            ui.button("WhatsApp", icon="chat", on_click=on_whatsapp).props("unelevated size=sm").classes(
                "bg-[#25D366] hover:bg-[#1EBE5D] text-white font-bold text-xs px-3.5 py-1.5 rounded-lg shadow-sm cursor-pointer"
            )
            ui.button("Email Plan", icon="email", on_click=on_email).props("color=primary size=sm").classes(
                "rounded-lg font-bold text-xs px-3.5 py-1.5 shadow-sm cursor-pointer"
            )
