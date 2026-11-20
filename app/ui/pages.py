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
        # Head HTML: Google Fonts + Material Icons protection (prevents ligature text bleed)
        ui.add_head_html("""
            <link rel="preconnect" href="https://fonts.googleapis.com">
            <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
            <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
            <link href="https://fonts.googleapis.com/icon?family=Material+Icons|Material+Icons+Outlined|Material+Icons+Round" rel="stylesheet">
            <style>
                body {
                    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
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
                    font-size: 0.8125rem;
                    line-height: 1.45;
                }
                .chat-markdown p { margin-bottom: 0.35rem; }
                .chat-markdown p:last-child { margin-bottom: 0; }
                .chat-markdown ul { margin-left: 1.1rem; list-style-type: disc; margin-bottom: 0.35rem; }
                .chat-markdown li { margin-bottom: 0.15rem; }
                .chat-markdown strong { color: #1C1917; font-weight: 700; }
                .chat-markdown blockquote {
                    border-left: 3px solid #FF5A36;
                    padding: 4px 8px;
                    color: #9A3412;
                    background: #FFF7ED;
                    border-radius: 4px;
                    margin: 4px 0;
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

        _render_header()

        with ui.row().classes("w-full h-[calc(100vh-68px)] no-wrap gap-4 p-4 max-w-full"):
            # Left Pane: Conversational Chat (Frosted Glass with warm cream tint)
            chat_col = ui.column().classes(
                "w-1/2 h-full bg-white/95 backdrop-blur-md rounded-2xl shadow-xl p-4 border border-stone-200 "
                "flex flex-col max-w-[50%]"
            )

            # Right Pane: Interactive Trip Canvas (Strict vertical scroll, zero horizontal spill)
            canvas_col = ui.column().classes(
                "w-1/2 h-full bg-stone-50/95 backdrop-blur-md rounded-2xl shadow-xl p-4 border border-stone-200 "
                "overflow-y-auto overflow-x-hidden max-w-[50%] flex flex-col"
            )

            with chat_col:
                _render_chat_panel(planner, canvas_col)

            with canvas_col:
                _render_empty_canvas(canvas_col)


def _render_header() -> None:
    """Renders the top branding, travel badges, and observability links with Aperol theme."""
    with ui.header().classes(
        "bg-stone-950/95 backdrop-blur-md text-white flex items-center justify-between px-6 py-2 shadow-lg border-b border-orange-500/30"
    ):
        with ui.row().classes("items-center gap-2.5"):
            ui.image(GENIE_AVATAR).classes("w-8 h-8 rounded-full shadow-md object-cover border border-orange-400/50")
            with ui.column().classes("gap-0"):
                ui.label("TravelGenie").classes("text-lg font-extrabold tracking-tight text-white")
                ui.label("AI Intelligent Travel Concierge").classes(
                    "text-[10px] font-semibold text-orange-400 tracking-wider uppercase"
                )
            ui.badge("Aperol Spritz Edition", color="orange-900").classes(
                "ml-2 text-[10px] font-bold px-2 py-0.5 rounded-full text-orange-200 border border-orange-500/30"
            )

        with ui.row().classes("items-center gap-3"):
            ui.button(
                "Phoenix Traces",
                icon="radar",
                on_click=lambda: ui.navigate.to("http://localhost:6006", new_tab=True),
            ).props("outline color=orange size=sm").classes(
                "rounded-lg text-orange-300 border-orange-500/50 hover:bg-orange-500/10 text-xs font-semibold"
            )
            with ui.row().classes("items-center gap-2 pl-3 border-l border-stone-800"):
                ui.image(USER_AVATAR).classes("w-6 h-6 rounded-full")
                ui.label("Shubhagam Gupta (VIP)").classes("text-xs font-semibold text-stone-200")


def _render_chat_panel(planner: TravelGeniePlanner, canvas: ui.column) -> None:
    """Renders conversational message history with markdown-rendered bubbles and suggestion pills.

    Args:
        planner: TravelGeniePlanner instance.
        canvas: The right-hand column container to update.
    """
    with ui.row().classes("items-center justify-between w-full pb-2.5 border-b border-stone-100"):
        with ui.row().classes("items-center gap-2"):
            ui.icon("auto_awesome", size="20px").classes("text-orange-500")
            ui.label("Conversational Concierge").classes("text-sm font-bold text-stone-900")
        with ui.row().classes("items-center gap-1.5"):
            ui.badge("Online", color="emerald-600").classes("text-[10px] px-2 py-0.5 font-bold text-white")
            ui.badge("AI Thinker", color="orange-100").classes(
                "text-[10px] px-2 py-0.5 font-semibold text-orange-800 border border-orange-200"
            )

    chat_scroll = ui.scroll_area().classes("w-full flex-grow py-2 px-1 space-y-3 overflow-x-hidden")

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
    with ui.row().classes("w-full gap-1.5 py-1.5 overflow-x-auto no-wrap border-t border-stone-100"):
        ui.label("Quick Inquiries:").classes("text-[11px] font-bold text-stone-400 self-center flex-shrink-0")

        def set_prompt(val: str) -> None:
            user_input.value = val

        ui.button(
            "🍷 Napa B&B + Wine & Music",
            on_click=lambda: set_prompt(
                "Plan a romantic trip to Napa for 2 I prefer wine tasting a B&B some activities and some time to enjoy music or show together."
            ),
        ).props("flat dense color=primary size=xs").classes(
            "bg-orange-50 hover:bg-orange-100 text-orange-950 border border-orange-200/80 rounded-full text-[11px] px-2.5 py-1 font-semibold flex-shrink-0"
        )

        ui.button(
            "🏔️ Tahoe Pivot under $1,000",
            on_click=lambda: set_prompt(
                "Its too expensive my budget is only $1000 this time. How about the same trip but to Lake Tahoe"
            ),
        ).props("flat dense color=primary size=xs").classes(
            "bg-amber-50 hover:bg-amber-100 text-amber-950 border border-amber-200/80 rounded-full text-[11px] px-2.5 py-1 font-semibold flex-shrink-0"
        )

        ui.button(
            "❄️ Tahoe Storm & Road Safety",
            on_click=lambda: set_prompt(
                "what is the weather in Lake Tahoe today. Is it safe to travel there since we have storm coming in westcoast"
            ),
        ).props("flat dense color=negative size=xs").classes(
            "bg-rose-50 hover:bg-rose-100 text-rose-950 border border-rose-200/80 rounded-full text-[11px] px-2.5 py-1 font-semibold flex-shrink-0"
        )

        ui.button(
            "✈️ Flying & Airport Buffer",
            on_click=lambda: set_prompt(
                "We are flying into SFO for a Napa trip. Please account for rental car return and airport departure buffer."
            ),
        ).props("flat dense color=info size=xs").classes(
            "bg-sky-50 hover:bg-sky-100 text-sky-950 border border-sky-200/80 rounded-full text-[11px] px-2.5 py-1 font-semibold flex-shrink-0"
        )

    with ui.row().classes("w-full items-center gap-2 pt-2 border-t border-stone-100"):
        user_input = (
            ui.input(placeholder="Ask anything (e.g. Napa escape, secluded retreat, storm safety, flight buffers)...")
            .classes("flex-grow rounded-xl text-xs")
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
        with ui.row().classes(f"w-full items-start gap-2.5 my-2 {align_class} no-wrap"):
            if not is_user:
                ui.image(avatar).classes("w-7 h-7 rounded-full flex-shrink-0 shadow-sm mt-0.5 object-cover")

            with ui.column().classes("gap-1 max-w-[85%]"):
                ui.label(name).classes(
                    f"text-[10px] font-semibold {'text-stone-400 text-right' if is_user else 'text-stone-500'}"
                )
                with ui.card().classes(f"{bubble_bg} p-3 rounded-2xl shadow-sm chat-markdown leading-relaxed"):
                    ui.markdown(text).classes("text-xs")

            if is_user:
                ui.image(avatar).classes("w-7 h-7 rounded-full flex-shrink-0 shadow-sm mt-0.5")


def _render_empty_canvas(container: ui.column) -> None:
    """Renders modern placeholder when no itinerary is active."""
    with container:
        with ui.column().classes("w-full h-full items-center justify-center text-stone-400 gap-3 text-center px-4"):
            ui.icon("travel_explore", size="60px").classes("text-orange-300 drop-shadow")
            ui.label("Your Dynamic Vacation Canvas").classes("text-lg font-extrabold text-stone-800")
            ui.label(
                "Tell TravelGenie where you would like to explore or click a quick suggestion.\n"
                "Your tailored itinerary, lodging spotlight, smart budget balance, and real-time travel advisories "
                "will render here in real time."
            ).classes("text-xs text-stone-500 max-w-sm leading-relaxed")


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
            "w-full max-w-full relative overflow-hidden mb-3 rounded-xl shadow-md border border-stone-200 p-0"
        ):
            ui.image(cover_image_url).classes("w-full h-32 object-cover")
            with ui.column().classes(
                "absolute inset-0 bg-gradient-to-t from-stone-950 via-stone-900/50 to-transparent p-3.5 justify-end"
            ):
                with ui.row().classes("items-center justify-between w-full"):
                    with ui.column().classes("gap-0"):
                        ui.label(itin.get("title", "Custom Travel Escape")).classes(
                            "text-lg font-bold tracking-tight text-white drop-shadow-md"
                        )
                        with ui.row().classes("items-center gap-1.5"):
                            ui.icon("place", size="16px").classes("text-orange-400")
                            ui.label(destination_name).classes("text-xs font-semibold text-stone-200 drop-shadow")
                    ui.badge("Curated for 2", color="orange-600").classes(
                        "text-[10px] font-bold px-2 py-0.5 rounded shadow-sm text-white"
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

    with ui.card().classes(f"w-full max-w-full {bg_color} border {border_color} p-3.5 mb-3 rounded-xl shadow-sm"):
        with ui.row().classes("items-center justify-between w-full mb-1.5"):
            with ui.row().classes("items-center gap-1.5"):
                ui.icon("warning" if not is_safe else "verified", size="20px").classes(
                    "text-rose-600" if not is_safe else "text-emerald-600"
                )
                ui.label(safety.get("alert_title", "Live Travel Advisory")).classes(f"font-bold text-xs {text_color}")
            ui.badge(
                safety.get("safety_status", "Active Status"),
                color="rose-600" if not is_safe else "emerald-600",
            ).classes("text-[10px] font-bold px-1.5 py-0.5 rounded text-white")

        cw = safety.get("current_weather", {})
        with ui.row().classes(
            "w-full justify-between flex-wrap gap-1.5 text-[11px] py-1.5 border-y border-rose-200/50 text-stone-700"
        ):
            ui.label(f"🌡️ Temp: {cw.get('temperature_f', 32):.0f}°F")
            ui.label(f"💨 Gusts: Up to {cw.get('wind_gusts_mph', 45):.0f} mph")
            ui.label(f"🌨️ Conditions: {cw.get('conditions', 'Storm')}")

        # Mountain Passes Status
        passes = safety.get("mountain_passes", [])
        if passes:
            ui.label("🏔️ Highway Mountain Passes Status:").classes("text-[11px] font-bold text-stone-800 mt-1 mb-0.5")
            for p in passes:
                with ui.column().classes("w-full bg-white/80 p-2 rounded border border-rose-200 mb-1"):
                    ui.label(f"• {p.get('route', '')}: {p.get('status', '')}").classes(
                        "text-[11px] font-semibold text-rose-900"
                    )
                    ui.label(f"  Hazard: {p.get('hazard', '')}").classes("text-[10px] text-stone-600")

        # Recommendations Checklist
        recs = safety.get("travel_recommendations", [])
        if recs:
            ui.label("⚠️ Advisory Checklist:").classes("text-[11px] font-bold text-stone-800 mt-1 mb-0.5")
            for r in recs:
                ui.label(f"✓ {r}").classes("text-[10px] text-stone-700 pl-1")


def _render_budget_card(budget: dict[str, float]) -> None:
    """Helper to render modern itemized cost breakdown with Aperol Spritz styling."""
    with ui.card().classes("w-full max-w-full bg-white border border-stone-200 p-3.5 mb-3 rounded-xl shadow-sm"):
        with ui.row().classes("items-center justify-between w-full mb-1.5"):
            with ui.row().classes("items-center gap-1.5"):
                ui.icon("account_balance_wallet", size="18px").classes("text-orange-500")
                ui.label("Itemized Estimated Budget (For 2 Adults)").classes("font-bold text-stone-800 text-xs")
            ui.label(f"Grand Total: ${budget.get('grand_total_usd', 0):,.2f}").classes(
                "font-extrabold text-sm text-orange-600"
            )

        with ui.row().classes("w-full justify-between flex-wrap gap-1.5 text-[11px] text-stone-600 pt-1"):
            ui.label(f"🏨 Lodging: ${budget.get('lodging_total_usd', 0):,.2f}").classes(
                "bg-orange-50/70 text-stone-700 border border-orange-200/60 px-2 py-0.5 rounded font-medium"
            )
            ui.label(f"🍽️ Dining: ${budget.get('dining_total_usd', 0):,.2f}").classes(
                "bg-orange-50/70 text-stone-700 border border-orange-200/60 px-2 py-0.5 rounded font-medium"
            )
            ui.label(f"🎟️ Activities: ${budget.get('activities_total_usd', 0):,.2f}").classes(
                "bg-orange-50/70 text-stone-700 border border-orange-200/60 px-2 py-0.5 rounded font-medium"
            )
            ui.label(f"🚗 Transit: ${budget.get('transport_total_usd', 0):,.2f}").classes(
                "bg-orange-50/70 text-stone-700 border border-orange-200/60 px-2 py-0.5 rounded font-medium"
            )


def _render_lodging_card(lodging: dict[str, Any]) -> None:
    """Helper to render selected accommodation spotlight card with renovation & setting badges."""
    with ui.card().classes("w-full max-w-full bg-white border border-stone-200 p-3.5 mb-3 rounded-xl shadow-sm"):
        with ui.row().classes("items-center justify-between w-full"):
            with ui.row().classes("items-center gap-1.5"):
                ui.icon("hotel", size="18px").classes("text-orange-500")
                ui.label(lodging.get("name", "Recommended Hotel")).classes("font-bold text-stone-900 text-xs")
            ui.badge(f"${lodging.get('nightly_rate_usd', 350):,.0f} / night", color="orange-600").classes(
                "text-[10px] font-bold px-1.5 py-0.5 rounded text-white"
            )

        with ui.row().classes("items-center gap-1.5 mt-0.5"):
            ui.label(f"📍 {lodging.get('location', '')}").classes("text-[10px] font-semibold text-stone-500")
            setting_raw = lodging.get("setting")
            if setting_raw:
                ui.badge(str(setting_raw).replace("_", " ").title(), color="stone-200 text-stone-800").classes(
                    "text-[9px] px-1.5 py-0.2"
                )

        ui.label(lodging.get("vibe", "")).classes("text-xs text-stone-700 mt-1 leading-relaxed")
        ui.label(f"🚶 {lodging.get('distance_to_dining', '')}").classes("text-[10px] text-stone-500 mt-0.5")

        # Proactive Renovation / Noise Warning
        renovation_txt = lodging.get("renovation_advisory")
        if renovation_txt:
            with ui.row().classes("w-full bg-amber-50 border border-amber-200 rounded p-2 mt-1.5 items-start gap-1.5"):
                ui.icon("construction", size="16px").classes("text-amber-600 mt-0.5")
                with ui.column().classes("gap-0"):
                    ui.label("Active Property Notice:").classes("text-[10px] font-bold text-amber-900")
                    ui.label(str(renovation_txt)).classes("text-[10px] text-amber-800 leading-tight")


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
        "w-full max-w-full bg-gradient-to-r from-orange-50 to-amber-50 border border-orange-200 p-3 mb-3 rounded-xl shadow-sm"
    ):
        with ui.row().classes("items-center gap-1.5 mb-0.5"):
            ui.icon(icon_name, size="16px").classes("text-orange-600")
            ui.label(title_text).classes("font-bold text-stone-900 text-xs")
        ui.label(detail_text).classes("text-[11px] text-stone-700 leading-relaxed")


def _render_days_accordion(days: list[dict[str, Any]]) -> None:
    """Helper to render day-by-day collapsible schedule with timeline styling."""
    ui.label("📅 Tailored Itinerary Timeline").classes("text-xs font-bold text-stone-800 mb-1.5")
    for day in days:
        with ui.expansion(f"Day {day.get('day', 1)}: {day.get('title', '')}", icon="calendar_today").classes(
            "w-full max-w-full bg-white mb-1.5 shadow-sm border border-stone-200 rounded-lg text-stone-800 font-semibold text-xs"
        ):
            for event in day.get("events", []):
                ui.label(f"• {event}").classes("text-[11px] text-stone-700 py-0.5 pl-2 font-normal leading-relaxed")


def _render_export_actions() -> None:
    """Helper to render WhatsApp and Email export triggers."""
    with ui.row().classes("w-full max-w-full justify-end gap-2 mt-2 pt-2 border-t border-stone-200"):

        def on_whatsapp() -> None:
            ui.notify("📱 Trip itinerary sent to WhatsApp successfully!", type="positive")

        def on_email() -> None:
            ui.notify("✉️ PDF Itinerary & Pass Safety Report sent to your email!", type="positive")

        ui.button("WhatsApp", icon="chat", on_click=on_whatsapp).props("color=emerald size=sm").classes(
            "rounded-lg font-semibold text-xs"
        )
        ui.button("Email Plan", icon="email", on_click=on_email).props("color=primary size=sm").classes(
            "rounded-lg font-semibold text-xs"
        )
