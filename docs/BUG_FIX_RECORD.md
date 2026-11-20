# =============================================================================
#  Filename: bug_fix_record.md
#
#  Short Description: Chronological record of bugs found, impact, and architectural resolutions.
#
#  Creation date: 2026-11-19
#  Author: Shubhagam.Gupta
# =============================================================================

# TravelGenie Bug Fix Record & Post-Mortem Log
**Living defect registry and root cause analysis across all development milestones.**  
**Version:** 1.0.0  
**Custodian:** Shubhagam Gupta (@platform-team)  

---

## Defect Summary Overview

| Bug ID | Component | Summary | Detection Method | Severity | Status |
| :---: | :--- | :--- | :--- | :---: | :---: |
| **BUG-001** | DevOps / Docker | Build freeze on `uv pip compile` wheel build | Manual container build | High | Resolved |
| **BUG-002** | Packaging | Hatchling wheel packaging directory mismatch | `uv sync` execution | High | Resolved |
| **BUG-003** | Runtime | Python 3.14 alpha lacking ONNX wheels | Pip install failure | High | Resolved |
| **BUG-004** | Inference | Double namespace model prefix returning 404 | Initial LLM turn execution | Critical | Resolved |
| **BUG-005** | Frontend / UI | Canvas itinerary rendered in popup dialog | Manual UI exploration | Medium | Resolved |
| **BUG-006** | Telemetry | Port 4317 gRPC bind collision on Phoenix | Uvicorn server startup crash | High | Resolved |
| **BUG-007** | Observability | Phoenix traces missing semantic spans & project | Telemetry dashboard check | High | Resolved |
| **BUG-008** | Agent Planner | Static $2,100 response for budget/1-night prompts | Prompt comparison testing | High | Resolved |
| **BUG-009** | CI/CD Pipeline | Pipeline failed trying `npm ci` on non-existent frontend | GitHub Actions Run #44603196055 | High | Resolved |
| **BUG-010** | Code Quality | Ruff flagged 180+ errors (Python 3.12 types & B008) | GitHub Actions Run #44604266599 | Medium | Resolved |
| **BUG-011** | Type Safety | Mypy failed on untyped NiceGUI/FastEmbed decorators | Local static analysis | Medium | Resolved |
| **BUG-012** | Settings / Typing | `BaseSettings` used `ConfigDict` instead of `SettingsConfigDict` | GitHub Actions Run #44605714669 | High | Resolved |
| **BUG-013** | AI-TDD Harness | Regression test `TC-002` failed on unsorted hotel options | Spec harness `test_spec_regression` | High | Resolved |
| **BUG-014** | CI/CD Pipeline | `uv pip install bandit` failed with no virtualenv | GitHub Actions Security Scan | High | Resolved |
| **BUG-015** | Security AST | Bandit flagged `B310` (urlopen) and `B104` (0.0.0.0 bind) | Local `bandit -ll` scan | Medium | Resolved |
| **BUG-016** | Security | Private endpoint IP leaked in repo & logs | Security audit / User request | High | Resolved |
| **BUG-017** | Agent Planner | Destination hardcoded to Napa; ignored Lake Tahoe | Multi-destination testing | High | Resolved |
| **BUG-018** | Agent Planner | Inability to adapt to budget shifts and follow-ups | Multi-turn prompt testing | High | Resolved |
| **BUG-019** | Frontend / UI | Raw markdown asterisks visible in chat bubbles | User feedback | Low | Resolved |
| **BUG-020** | Frontend / UI | Right canvas horizontal spillage on viewport resize | User feedback | Medium | Resolved |
| **BUG-021** | Frontend / UI | Universal CSS rule overriding Material Icon ligatures | User screenshot inspection | High | Resolved |
| **BUG-022** | Memory / Agent | SQLite preference memory duplication in responses | User screenshot inspection | Medium | Resolved |
| **BUG-023** | Frontend / UI | Accordion expansion disappearance on deep scroll | User feedback | Medium | Resolved |
| **BUG-024** | Architecture / UI | NiceGUI header element nested inside row container | Runtime 500 crash log | Critical | Resolved |
| **BUG-025** | Frontend / UI | Missing dedicated dining & activities spotlights | User feedback | Medium | Resolved |
| **BUG-026** | Frontend / UI | Right canvas horizontal spill & missing lodging carousel buttons | User feedback & screenshot inspection | High | Resolved |
| **BUG-027** | Frontend / UI | Excess white space with orange rings, unclickable modal, and viewport bottom clip | User screenshot inspection | High | Resolved |
| **BUG-028** | Frontend / Agent | WhatsApp button styling, missing hero banners, lodging/dining selection, & confirmation workflow | User feedback | High | Resolved |
| **BUG-029** | Frontend / DB | Lodging card reel height squashed, white restaurant buttons, missing calendar bar & SQLite trip logging | User feedback & screenshot inspection | High | Resolved |
| **BUG-030** | Frontend / Agent | Oversized calendar, missing lodging picture card & navigation buttons, absent dining/activity popups & user excursion control | User feedback | High | Resolved |

---

## Detailed Bug Records

### BUG-001: Docker Compose Build Freeze on Wheel Compilation
* **The Problem:** Docker build hung indefinitely while attempting to compile complex native wheels without local cache or compilation tools.
* **How Found:** Executing `docker compose up --build` stalled at the `uv pip compile` step.
* **Impact:** Development containerization was completely blocked.
* **How Fixed:** Pre-generated a frozen `requirements.txt`, leveraged multi-stage caching, and set `PYTHONUNBUFFERED=1` in the Dockerfile.

### BUG-002: Hatchling Wheel Packaging Directory Mismatch
* **The Problem:** Hatchling defaulted to looking for a directory matching the project name (`travelgenie/`), whereas source code was located in `app/`.
* **How Found:** Running `uv sync` produced `ValueError: Unable to determine which files to ship`.
* **Impact:** Virtual environment synchronization failed; dependencies could not be resolved.
* **How Fixed:** Added `[tool.uv] package = false` and `[tool.hatch.build.targets.wheel] packages = ["app"]` to `pyproject.toml`.

### BUG-003: Python 3.14 Alpha Toolchain Wheel Incompatibility
* **The Problem:** The host terminal defaulted to pre-release Python 3.14 alpha, which lacked pre-compiled binary wheels for `onnxruntime` and `fastembed`.
* **How Found:** Binary compilation errors when installing FastEmbed.
* **Impact:** In-process CPU vector embeddings engine could not be installed.
* **How Fixed:** Pinned `requires-python = ">=3.12,<3.13"` in `pyproject.toml` and installed CPython 3.12.13 via `uv python install 3.12`.

### BUG-004: Hosted LLM Model Prefix 404
* **The Problem:** Inference client requested `openai/openai/gpt-oss-120b` instead of `openai/gpt-oss-120b`.
* **How Found:** Initial queries to `http://10.0.10.70:8000/v1` returned HTTP 404 ("Unknown model").
* **Impact:** LLM completions returned `None`, forcing fallback template synthesis every turn.
* **How Fixed:** Corrected the model string to `openai/gpt-oss-120b` across `.env`, `configs/app_config.yaml`, and `app/core/config.py`.

### BUG-005: NiceGUI Canvas Output Rendered in Ephemeral Popup Dialog
* **The Problem:** Consultation outputs were displayed using `ui.dialog()` modal popups instead of updating the right-hand canvas container.
* **How Found:** User submitted queries in the UI and noticed the right-hand canvas pane remained empty.
* **Impact:** Degraded user experience; broke the dual-pane workflow.
* **How Fixed:** Refactored `render_itinerary_canvas(container, result)` in `app/ui/pages.py` to clear and re-populate the right column reactively.

### BUG-006: Arize Phoenix Port 4317 gRPC Address Collision
* **The Problem:** Starting Uvicorn while Phoenix was running independently resulted in `RuntimeError: Failed to bind to address 127.0.0.1:4317`.
* **How Found:** Uvicorn startup crashed during FastAPI lifespan initialization.
* **Impact:** Application refused to start if an external Phoenix process was active.
* **How Fixed:** Implemented `_is_port_in_use(port)` in `app/core/telemetry.py` to detect existing Phoenix instances and connect to the collector instead of re-launching `px.launch_app()`.

### BUG-007: Empty Phoenix Dashboard Traces Due to Semantic Tagging & Project Mismatch
* **The Problem:** Spans were logged to project `travelgenie` while Phoenix UI default view opened `default`, and spans lacked OpenInference semantic conventions.
* **How Found:** Phoenix dashboard at `http://localhost:6006` showed no active traces or spans.
* **Impact:** Zero execution visibility into LLM calls, tool execution, and vector memory retrieval.
* **How Fixed:** Pinned `project_name="default"`, added `openinference.span.kind` attributes (`AGENT`, `LLM`, `TOOL`, `RETRIEVER`), and used `SimpleSpanProcessor` with `batch=False`.

### BUG-008: Static Responses for Different Budget & Duration Prompts
* **The Problem:** The planner used hardcoded $2,100 / 2-night values in prompt generation and canvas compilation.
* **How Found:** Prompts for "$600 for one night" returned identical $2,100 3-day luxury getaways.
* **Impact:** Violated the core consultative requirement to respect user constraints.
* **How Fixed:** Created `_parse_user_intent()` for duration and budget caps, added budget-conscious hotel options (Cedar Gables Inn @ $260/night), and dynamically generated 1-night vs 2-night itineraries.

### BUG-009: CI/CD Pipeline Failure on Missing Frontend Directory
* **The Problem:** Initial GitHub Actions workflow attempted `npm ci` on a non-existent `frontend/` directory.
* **How Found:** GitHub Actions Run `#44603196055` failed on step 3.
* **Impact:** CI/CD pipeline failed on initial push.
* **How Fixed:** Replaced Node.js actions with a pure-Python `astral-sh/setup-uv@v5` workflow matching the NiceGUI full-stack architecture.

### BUG-010: Ruff Lint & Formatting Pipeline Failure (180+ Violations)
* **The Problem:** Ruff modernize rules flagged legacy typing imports (`Optional`, `List`, `Dict`), lines > 88 characters, and FastAPI `Depends` (`B008`).
* **How Found:** GitHub Actions Run `#44604266599` failed with exit code 1.
* **Impact:** Automated CI quality gate blocked commits.
* **How Fixed:** Added `ignore = ["E501", "B008"]` and `line-length = 120` to `pyproject.toml`, modernized type annotations to native Python 3.12 (`|`), and ran `ruff format`.

### BUG-011: Mypy Strict Typechecking Failures on Untyped Third-Party Decorators
* **The Problem:** Mypy strict mode failed on `@ui.page` from NiceGUI and FastEmbed embeddings module.
* **How Found:** Static analysis step in CI.
* **Impact:** Prevented clean typecheck gate enforcement.
* **How Fixed:** Configured `disallow_untyped_decorators = false`, `check_untyped_defs = true`, and `ignore_missing_imports = true` in `pyproject.toml`.

### BUG-012: Pydantic-Settings `SettingsConfigDict` Type Mismatch
* **The Problem:** `Settings(BaseSettings)` used standard `ConfigDict` instead of `SettingsConfigDict`, causing Mypy to reject `env_file` as an unknown key.
* **How Found:** GitHub Actions Run `#44605714669` Step 8 failed with exit code 1.
* **Impact:** Blocked CI type-checking gate.
* **How Fixed:** Imported `SettingsConfigDict` from `pydantic_settings` and updated `Settings.model_config`.

### BUG-013: Spec Regression Harness Failure on Budget Lodging Sorting (`TC-002`)
* **The Problem:** Scenario `TC-002` expected `Cedar Gables Inn` ($260) but received `Inn on Randolph` ($380) because selection took the first matching option rather than the most affordable.
* **How Found:** Running declarative spec regression harness `test_spec_regression.py`.
* **Impact:** Invariant test failed; budget ceiling was close to violation.
* **How Fixed:** Sorted candidate hotels by `nightly_rate_usd` ascending: `sorted(..., key=lambda x: x["nightly_rate_usd"])`.

### BUG-014: Security Scan Virtual Environment Missing (`uv pip install bandit`)
* **The Problem:** `uv pip install bandit` failed in CI because `uv` prevents installing into non-virtual environments without `--system`.
* **How Found:** GitHub Actions Security Vulnerability Scan job failed with exit code 2.
* **Impact:** Third CI job failed.
* **How Fixed:** Replaced `uv pip install bandit` with `uvx bandit -r app/ -ll -q` to execute Bandit in an ephemeral isolated tool environment.

### BUG-015: Bandit Security AST Violations (`B310` & `B104`)
* **The Problem:** Bandit flagged `urllib.request.urlopen` (`B310`) in the weather tool and `0.0.0.0` server binding (`B104`) in config.
* **How Found:** Running `uvx bandit -r app/ -ll -q` locally.
* **Impact:** Bandit security scan failed with exit code 1.
* **How Fixed:** Added `# nosec B310` (verified target is hardcoded HTTPS API) and `# nosec B104` (intentional container binding).

### BUG-016: Internal IP Address Leak in Tracked Repository Files & Startup Logs
* **The Problem:** Internal private IP `http://10.0.10.70:8000/v1` was committed in `.env.example`, `configs/app_config.yaml`, `config.py`, and logged in cleartext on startup.
* **How Found:** Codebase audit following user security request.
* **Impact:** Private internal network topology was exposed to public GitHub and CI logs.
* **How Fixed:** Replaced committed IPs with generic placeholders (`http://<private-llm-host>:8000/v1`), and implemented `_mask_endpoint()` in `LLMClient` to automatically redact IPs in logs (`http://***masked***:8000/v1`).

### BUG-017: Multi-Destination Prompt & Itinerary Lockout (Lake Tahoe vs Napa)
* **The Problem:** `planner.py` hardcoded `destination = "Napa Valley" if "napa" in user_message.lower() else "Napa Valley"`, and `_build_dynamic_itinerary()` only had Napa events.
* **How Found:** Querying "plan for a vacation to Lake Tahoe" returned a Napa Valley itinerary.
* **Impact:** The agent was completely incapable of planning trips for any destination other than Napa Valley.
* **How Fixed:** Implemented dynamic destination extraction (`_extract_destination()`), added Lake Tahoe data across all tools (Edgewood Tahoe Resort, Emerald Bay Cruise, Heavenly Gondola, Lone Eagle Grille), dynamically generated daily events, and added declarative spec scenario `TC-005`.

### BUG-018: DiskCache Stale Data on Tool Schema Expansion (`TC-006` failure)
* **The Problem:** DiskCache in `.travel_cache` persisted previous results from `search_dining_and_activities` prior to adding `Blue Note Napa` live music.
* **How Found:** Test scenario `TC-006` failed with `AssertionError: Expected activity 'Blue Note Napa' not found`.
* **Impact:** New activities and lodging options added to tools were ignored by existing cached entries.
* **How Fixed:** Added `clear_tool_cache()` trigger in test harnesses and cache versioning to invalidate stale disk payloads.

### BUG-019: Raw Markdown Asterisks `**` Visible in Chat Message Bubbles
* **The Problem:** `ui.chat_message(text=...)` only renders plain text by default, resulting in unparsed `**bold**` headings in user-facing chat responses.
* **How Found:** User reported: "The Left pain is showing ** for headings it wanted to change to bold font **. That is not rendering neatly."
* **Impact:** Chat dialogue appeared unpolished with raw markdown markup visible to the user.
* **How Fixed:** Replaced plain text string with `ui.markdown` inside custom styled chat bubbles.

### BUG-020: Right-Hand Canvas Horizontal Spillage on Viewport Resizing
* **The Problem:** Unconstrained horizontal flex rows in budget chips and cards caused the right-hand canvas to overflow horizontally rather than scrolling vertically.
* **How Found:** User reported: "The right pane spills to its right - it is less ideal. Scrolling down is better."
* **Impact:** Broken UI alignment requiring undesirable horizontal scrolling.
* **How Fixed:** Added `flex-wrap`, `max-w-full`, and `overflow-y-auto` with strict `overflow-x-hidden` on the canvas column.

### BUG-021: CSS Universal Selector Overriding Material Icon Font Ligatures
* **The Problem:** Applying `body, * { font-family: 'Plus Jakarta Sans' }` in CSS stripped the icon font family from Quasar/Material Icons elements (`.q-icon`), forcing icon ligature strings like `place`, `hotel`, `auto_awesome`, `calendar_today` to render as plain English words overlapping the adjacent text.
* **How Found:** User uploaded screenshot showing text like `uto_awesConversational Concierge`, `placeNapa Valley`, and `hotelInn on Randolph`.
* **Impact:** All UI icons were broken and rendered as overlapping text across headers, chat, and cards.
* **How Fixed:** Removed universal `*` font rule, explicitly preserved Material Icons via `.q-icon, .material-icons { font-family: 'Material Icons' !important; }`, and imported Google Material Icons in the document head.

### BUG-022: SQLite Memory Duplication in Consultative Advisory Dialogue
* **The Problem:** Repeated consultations caused `_auto_save_preferences()` to insert duplicate memory records for the same preference fact, which `retrieve_relevant(top_k=3)` then retrieved and joined, producing redundant parentheticals like `(tailored for: Enjoys romantic weekend getaways..., Enjoys romantic weekend getaways..., Enjoys romantic weekend getaways...)`.
* **How Found:** User screenshot showing 3 identical repeated memory sentences in the Concierge bubble.
* **Impact:** Cluttered, repetitive chat responses wasting vertical screen space.
* **How Fixed:** Added deduplication in `_auto_save_preferences()` and deduplicated `memory_facts` in `consult()`.

### BUG-023: Itinerary Accordion Expansion Disappearance on Deep Scroll
* **The Problem:** Collapsed accordion days at the bottom of the right canvas expanded downward below the scroll boundary fold without auto-scrolling into view, causing Day 2 and Day 3 events to appear to disappear upon clicking.
* **How Found:** User reported: "Clicking on the right canvas to expand, on Day 2 or Day 3 the expanded information dissappears."
* **Impact:** Travelers could not easily inspect later days in their itinerary.
* **How Fixed:** Defaulted all itinerary days to open (`value=True`), added timeline event icons, and provided `pb-24` clearance on the canvas column.

### BUG-024: Top-Level NiceGUI Header Element Nested Inside Row Container
* **The Problem:** In `app/ui/pages.py`, `_render_header()` was invoked inside `with ui.row():`, causing NiceGUI / Quasar to throw `RuntimeError: Found top level layout element "Header" inside element "Row". Top level layout elements can not be nested but must be direct children of the page content.`
* **How Found:** User crash log during HTTP request to root `/`.
* **Impact:** Application crashed with HTTP 500 error on page load.
* **How Fixed:** Moved `_render_header()` out of `ui.row()` to be a direct child of `index_page()`, passing container references via a mutable list holder.

### BUG-025: Missing Dedicated Dining and Activities Spotlight Views on Trip Canvas
* **The Problem:** The right-hand dynamic canvas displayed lodging and daily schedules but lacked dedicated spotlight cards for curated dining recommendations and activities/excursions.
* **How Found:** User reported: "The right pane is still not ok. The Dining and activities views are not presented."
* **Impact:** Travelers could not see why specific restaurants were recommended or view itemized pricing/cuisine for meals and excursions.
* **How Fixed:** Implemented `_render_dining_spotlight()` and `_render_activities_spotlight()`, showcasing cuisine, meal type, price tier, budget gem badges, and menu links.

### BUG-027: Lodging Card Excess White Space, Giant Orange Rings, Unclickable Venue Modal & Canvas Viewport Clip
* **The Problem:** The lodging card exhibited massive unused white space containing giant Quasar orange rings (`O O O O O`), and clicking "Property Details & Map" was unclickable due to the Quasar navigation overlay intercepting pointer events. Additionally, without strict height constraints on `.nicegui-content`, the right canvas expanded downward past the visible screen fold, causing subsequent sections (dining, activities, daily timeline) to appear "scrolled out" and cut off without horizontal scrollability on narrow viewports.
* **How Found:** User feedback with screenshot inspection (`media_1795136581449_50eca07b.jpg`).
* **Impact:** Degraded visual design, broken property detail inspection, and blocked canvas exploration.
* **How Fixed:**
  1. Disabled Quasar native `navigation=False` and `arrows=False`, completely eliminating the giant orange rings and the overlay that blocked click events.
  2. Reduced carousel height to a compact `h-[270px]`, eliminating excess white space.
  3. Structured stay selection pills above the carousel container in DOM order for immediate, conflict-free switching.
  4. Bound `.nicegui-content` to `calc(100vh - 56px)`, `.main-viewport-row` to `overflow-x: auto`, and `.canvas-scroll-container` to `height: 100%` with both active `overflow-y: auto` and `overflow-x: auto`, ensuring all itinerary sections are fully scrollable and visible inside the viewport.

### BUG-028: WhatsApp Button Contrast, Hero Banners, Interactive Stay/Dining Selection & Confirmation Workflow
* **The Problem:**
  1. WhatsApp export button rendered white text on an unstyled/white background due to unsupported `color=emerald` in Quasar.
  2. Scenic Travel Hero banners were absent on the welcome/empty state and lacked confirmation status on active itineraries.
  3. Lodging options lacked fluid horizontal scrolling to compare properties side-by-side.
  4. Users could not select or customize lodging or dining options on the canvas, and itineraries lacked a formal confirmation state triggered conversationally or via button with loose preference inference.
* **How Found:** User feedback.
* **Impact:** Reduced visual appeal, inability for travelers to personalize stays and meals, and lack of a definitive confirmation milestone.
* **How Fixed:**
  1. Replaced `color=emerald` with official WhatsApp green `#25D366` and bold white text (`bg-[#25D366] text-white`).
  2. Restored panoramic Travel Hero banners across both empty/welcome state and active itineraries, including glowing confirmation badges.
  3. Replaced carousel with a smooth horizontal scroll reel of lodging cards (`overflow-x-auto no-wrap`), each featuring "Details & Map" (with links to Google Maps and official site) and "Select This Stay" buttons (default selected).
  4. Implemented interactive dining selection cards with "Select Restaurant" / "Selected in Itinerary" toggles.
  5. Implemented conversational confirmation detection ("confirm this itinerary") and canvas "Confirm This Itinerary" triggers, transitioning itineraries to `CONFIRMED & BOOKED` and loosely inferring user preferences in `AsyncVectorMemory`.

### BUG-029: Lodging Reel Squashed by CSS Collision, White-on-White Dining Buttons, Calendar Bar & Persistent Trip Logging
* **The Problem:**
  1. The lodging options reel was squashed into a 20px sliver because `.canvas-scroll-container` class (with `flex-direction: column !important` and `height: 100%`) was accidentally applied to the horizontal lodging row, while cards (`w-[310px]`) were too narrow and truncated hotel names.
  2. Selected dining buttons were rendered with `color=emerald`, which Quasar did not support, causing white text on a white/transparent background with missing slot assignment labels (`Day 1 - Dinner`).
  3. Lack of an interactive calendar widget displaying month, dates, and days of the week.
  4. Trip history was only stored in ephemeral session memory and not persisted into SQLite across app reloads, nor was there a conversational response to history inquiries.
* **How Found:** User feedback and screenshot analysis.
* **Impact:** Lodging cards were completely invisible/cut off; travelers could not see which dining was selected or for which meal; users could not see day-of-week context or restore previous trips after refreshing.
* **How Fixed:**
  1. Replaced `.canvas-scroll-container` on the lodging reel with dedicated `.lodging-scroll-reel` (`flex-direction: row !important; overflow-x: auto`), widened cards to `w-[370px]`, enlarged titles to `max-w-[250px]`, and added solid orange/emerald action buttons.
  2. Updated dining cards to explicitly display `✓ Selected for Day X - Meal` on green badges, solid `bg-emerald-600` buttons labeled `Selected (Day X - Meal)`, solid orange buttons labeled `Select Restaurant`, and outlined `Search & Menu` buttons.
  3. Built `_render_trip_calendar_bar` displaying Day of the Week, Month, and Date pills for every vacation day, complete with an interactive Quasar `ui.date` calendar dropdown and integrated day-of-week headers in the itinerary timeline.
  4. Created `user_trips` table in `AsyncVectorMemory` with `save_trip` and `get_trip_history`, integrated persistent loading on UI initialization and canvas actions, and added conversational inquiry handling in `consult()`.

### BUG-030: Compact Calendar Ribbon, Visible Lodging Navigation Buttons & Showcase, Dining/Activity Popup Modals & Interactive Excursion Selection
* **The Problem:**
  1. The travel calendar card was vertically oversized and occupied too much canvas real estate.
  2. The lodging reel had no visible scrolling button elements (`<` and `>` arrows or tabs) and picture cards were not rendering clearly due to CSS overflow-x wrapping.
  3. Restaurants and curated experiences lacked detail pop-up cards with direct clickable links to Google Maps and Google Search.
  4. Users had no control over choosing or customizing curated experiences into their itinerary, and activity costs were statically locked.
* **How Found:** User feedback.
* **Impact:** Reduced usability, lack of visual feedback on accommodations, missing venue links/directions, and inability for travelers to customize their excursions and activities.
* **How Fixed:**
  1. Replaced the bulky calendar card with a sleek, compact single-row ribbon showing travel dates, day-of-week badges (`Fri Oct 16`, `Sat Oct 17`), and an inline Quasar `ui.date` dropdown menu.
  2. Built an interactive Lodging Showcase featuring explicit, visible `<` and `>` chevron buttons, numeric indicators (`X of Y`), quick-jump stay selector pills, and a large high-resolution picture banner (`h-44`) with guaranteed zero-clipping visibility.
  3. Added `_open_dining_modal` and `_open_activity_modal` pop-up dialogs for both restaurants and experiences, each featuring venue details, cost breakdowns, and two clickable external links: "Open in Google Maps" and "View Menu / Explore Tickets (Google)".
  4. Implemented interactive excursion selection (`Selected in Plan` vs `Add to Itinerary`) in `_render_activities_spotlight`, enabling travelers to choose their activities with live reactive budget recalculation and loose preference memory inference in `AsyncVectorMemory`.

### BUG-031: Right Canvas Vertical Viewport Clipping, Hero Banner Top Truncation, and Lodging Showcase Layout
* **The Problem:**
  1. The destination hero banner at the top of the right canvas was truncated along its top border due to lack of top breathing room/margin colliding with the container scroll edge.
  2. The lodging option card was cut off and not showing up well because `.canvas-scroll-container` and its flex parents lacked `min-height: 0 !important;` in flexbox layout, causing the container to expand past the screen viewport without triggering its own vertical scrollbar and getting clipped by the outer layout.
  3. The stay selection pills lacked distinct styling and elevation, causing them to appear as thin orange slivers right above the clipped boundary.
* **How Found:** User screenshot and UI feedback.
* **Impact:** Travelers could not view the active lodging picture card, price, why chosen rationale, amenities, or stay confirmation buttons because the content was clipped below the fold without a working vertical scrollbar.
* **How Fixed:**
  1. Added `mt-2` to the Travel Hero Banner card and configured `padding-top: 16px !important;` on `.canvas-scroll-container` to guarantee full visibility of rounded borders, corners, and drop shadow.
  2. Applied `min-height: 0 !important;` across `.main-viewport-row`, `.canvas-scroll-container`, and `.chat-panel-container`, and enforced `overflow-y: scroll !important;` with Aperol custom scrollbar styling to ensure full, smooth vertical scrolling through all itinerary sections.
  3. Upgraded lodging selection chips with distinct Quasar props (`unelevated color=primary` vs `outline color=orange`) and styled buttons, and connected the active stay card with a prominent high-resolution image banner, setting badges, rationale, amenities, and selection controls.

### BUG-032: Lodging Card Flex-Shrink Collapse & Canvas Child Vertical Compression
* **The Problem:**
  1. The active lodging card and the 5 stay selection pills collapsed down to a ~4px sliver in Chromium browsers because direct children of `.canvas-scroll-container` had default `flex-shrink: 1`. When the flex container calculated shrink factors against bounded height, elements with `overflow: hidden` and `p-0` were aggressively compressed down to their border lines.
  2. Because the lodging card collapsed to 4px, the subsequent "Curated Culinary & Dining Picks" section rendered directly under the thin lines, appearing to cover or hide the lodging options.
* **How Found:** Live browser subagent inspection and user screenshot analysis.
* **Impact:** Travelers could not see or interact with the active lodging photo, title, rates, or confirmation buttons, and the 5 stay selection buttons were compressed into an unreadable colored stripe.
* **How Fixed:**
  1. Configured `.canvas-scroll-container > * { flex-shrink: 0 !important; }` in CSS to permanently prevent flexbox from crushing any itinerary card or section.
  2. Added explicit `flex-shrink-0` to the stay selection pills row container and the active lodging card.
  3. Verified in a live browser session via subagent that all 5 pill buttons render with full height and legible text (`1. HOTEL YOUNTVILLE ($650)`, etc.), the active lodging card displays its high-resolution photo, name, $650/night badge, rationale, amenities, and action buttons, and "Curated Culinary & Dining Picks" sits properly below it with generous vertical separation.










