# TravelGenie UI/UX Design & Engineering Guide
**Version:** 1.0.0  
**Target Architecture:** NiceGUI (FastAPI + Vue 3 / Quasar + Tailwind CSS)  
**Author:** TravelGenie Engineering & UI Design Team  
**Scope:** Conversational Split-Pane Concierge & Interactive Dynamic Canvas

---

## 1. Architectural Philosophy: The Dual-Pane Agent Interface

Modern AI agent applications cannot rely on chat bubbles alone. Long-form itineraries, itemized budgets, and accommodation comparisons become illegible when forced into traditional messaging streams.

```
+---------------------------------------------------------------------------------------+
|  TOP NAVIGATION BAR (56px) - Branding, Status, Memory Dropdown, Reset Milestone      |
+-------------------------------------------+-------------------------------------------+
|  LEFT PANE: CONVERSATIONAL CONCIERGE      |  RIGHT PANE: INTERACTIVE TRIP CANVAS      |
|  - Frosted glass cream container (50%)    |  - Dedicated scrollable canvas (50%)      |
|  - User inputs & AI assistant turns       |  - Living itinerary rendered in real time |
|  - Preference capture & intent parsing    |  - Stays, dining, activities, maps, budget|
|  - WhatsApp & Email export triggers       |  - Click-to-select & milestone confirm    |
+-------------------------------------------+-------------------------------------------+
```

1. **Left Pane (Conversational Concierge):** Fluid conversational stream that captures traveler intent, clarifies preferences, infers habits, and displays concise summaries.
2. **Right Pane (Living Trip Canvas):** High-density, rich reactive canvas that organizes complex spatial, financial, and logistical data into interactive widgets.

---

## 2. Core Lessons Learned from Debugging & User Feedback

During iterative user feedback and live browser verification, seven critical UI/UX and CSS engineering lessons emerged:

### Lesson 1: The Flexbox Shrink Trap (`flex-shrink: 0`)
* **The Symptom:** Lodging cards and stay buttons compressed into a ~4px colored sliver, making it look as though "Curated Culinary & Dining Picks" had swallowed the lodging section.
* **The Cause:** In CSS flexbox, flex children default to `flex-shrink: 1`. When a container has a fixed height (`100%`) and `overflow-y: scroll`, flexbox calculates shrink factors *before* initiating scroll. Elements with `p-0` and `overflow: hidden` lack natural height resistance and are crushed to zero.
* **The Rule:** Any scrollable flex column container MUST protect its cards with:
  ```css
  .canvas-scroll-container > * {
      flex-shrink: 0 !important;
  }
  ```
  Additionally, component cards must explicitly carry `flex-shrink-0`.

### Lesson 2: The Viewport Bounding Rule (`min-height: 0`)
* **The Symptom:** The right canvas failed to show a vertical scrollbar, causing all lower sections (dining, activities, daily timeline) to be clipped invisible below the screen fold.
* **The Cause:** In CSS flexbox, flex items default to `min-height: auto`. This prevents flex children from shrinking below their content size. If the canvas has 2,000px of content, it grows to 2,000px, never triggering its own `overflow-y: scroll`. The outer layout (`overflow: hidden`) then chops off the entire lower screen.
* **The Rule:** Every container in the flex hierarchy leading to a scroll area MUST define `min-height: 0`:
  ```css
  .main-viewport-row, .canvas-scroll-container, .chat-panel-container {
      min-height: 0 !important;
  }
  ```

### Lesson 3: Component Ergonomics: Showcase Card vs. Squashed Reel
* **The Symptom:** Horizontal reels with 5 full cards side by side (`w-[370px]`) either spilled horizontally out of the pane or compressed into narrow illegible strips. Conversely, 5 small numbered buttons without context looked like squashed cards.
* **The Solution:** The **Featured Showcase Pattern**:
  * **Header:** Title + Total Count badge (`5 Curated Stays`) + Explicit `<` and `>` arrow navigation.
  * **Quick-Jump Pills:** Prominent styled chips with stay name and price (`1. Hotel Yountville ($650)`), using solid Aperol primary for active and crisp outline for inactive.
  * **Active Showcase Card:** High-resolution cover photo (`h-44 object-cover`), nightly rate badge, "Why Chosen" rationale, amenities badges, and dual action buttons.
  * **Bottom Micro-Indicators:** Compact pagination dots reflecting current slide index without excessive whitespace.

### Lesson 4: Top Border Truncation & Breathing Room
* **The Symptom:** The destination hero banner at the top of the canvas had its top border, rounded corners, and shadow cut off by the top edge of the scroll container.
* **The Cause:** Aligning an `overflow: hidden` card flush against the top (`mt-0`) of an `overflow-y: scroll` container clips anti-aliased pixel boundaries.
* **The Rule:** Always enforce top breathing room:
  ```python
  # Card container
  ui.card().classes("... mt-2 rounded-2xl shadow-md ...")
  ```
  ```css
  .canvas-scroll-container {
      padding-top: 16px !important;
  }
  ```

### Lesson 5: Contrast Safety & Theme Defaults
* **The Symptom:** White text on white backgrounds (e.g. WhatsApp export button, Quasar default buttons with unsupported color props like `color=emerald`).
* **The Rule:** 
  * Never rely on framework defaults for brand-critical buttons.
  * WhatsApp must strictly be `#25D366` green background with pure white text: `bg-[#25D366] text-white hover:bg-[#20bd5a]`.
  * Success and confirmation states must use explicit Tailwind utility classes: `bg-emerald-600 text-white font-bold`.

### Lesson 6: Progressive Disclosure (Modals vs. Embedded Iframes)
* **The Symptom:** Embedded mobile frames for hotel/restaurant websites failed to load due to `X-Frame-Options: DENY` and CSP headers from external sites.
* **The Solution:** Use rich native Quasar dialogs (`ui.dialog()`) for venue inspection:
  * Display high-res hero image, vibe, setting, address, amenities, and renovation notices.
  * Provide dual external action links that open cleanly in new tabs:
    1. **View on Google Maps** (Directions & street view)
    2. **View Menu & Official Site** (Reservations & tickets)

### Lesson 7: Two-Stage Milestone Selection
* **The Symptom:** Users want to compare options without prematurely committing to a final booking.
* **The Solution:**
  1. **Stage 1 (Component Selection):** Users can switch stays, toggle excursions, and select dining slots. Every change reactively recalculates the itemized budget and persists user preferences into SQLite memory.
  2. **Stage 2 (Itinerary Milestone Confirmation):** A dedicated **"Confirm This Itinerary"** button locks the trip, updates the canvas banner to a green `✓ CONFIRMED & BOOKED` badge, and triggers final trip archiving.

---

## 3. The TravelGenie Aperol Spritz Vacation Design Palette

To evoke high-end vacation warmth, the UI uses the **Aperol Spritz Palette**:

| Role | Color Name | Hex Code | Purpose |
| :--- | :--- | :--- | :--- |
| **Primary** | Aperol Coral | `#FF5A36` | Primary action buttons, active navigation, key icons, badges |
| **Secondary** | Sunburst Orange | `#EA580C` | Hover states, borders, secondary badges, date highlights |
| **Accent** | Prosecco Gold | `#D97706` | VIP tags, ratings, budget grand total highlights |
| **Positive** | Emerald Palm | `#059669` | Confirmed bookings, selected items, safety verified badges |
| **Warning/Alert** | Rose / Amber | `#E11D48` / `#F59E0B` | Mountain pass storm advisories, road hazard alerts |
| **Neutral Canvas** | Warm Cream / Stone | `#FAFAF9` / `#F5F5F4` | Canvas background, subtle card borders, frosted panels |
| **Typography** | Espresso Stone | `#1C1917` / `#44403C` | High-contrast, legible headings and prose |

---

## 4. Typography Stack

* **Primary Heading Font:** `Outfit`, sans-serif (Weights: 600, 700, 800)
  * Geometric, modern, friendly vacation aesthetic with high legibility on high-DPI displays.
* **Body / UI Font:** `Plus Jakarta Sans`, sans-serif (Weights: 400, 500, 600)
  * Clean typographic rhythm with optimized tabular numerals for budgets and dates.
* **System Fallback:** `system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif`

---

## 5. Standard Component Specs

### 5.1 Travel Hero Banner
* **Container:** `rounded-2xl shadow-md border border-stone-200 overflow-hidden mb-4 mt-2 flex-shrink-0`
* **Image:** `h-40 object-cover w-full`
* **Overlay:** `bg-gradient-to-t from-stone-950 via-stone-900/60 to-transparent`
* **Elements:** Title (`text-xl font-extrabold text-white`), Location badge (`place` icon), and Milestone Status badge (`Confirm Itinerary` vs `✓ CONFIRMED & BOOKED`).

### 5.2 Travel Calendar Ribbon
* **Height:** Single compact row (`py-2 px-3.5`).
* **Content:** Date range (`Fri, Oct 16 – Sun, Oct 18, 2026`), Duration pill (`3D • 2N`), Individual Day pills (`Day 1: Fri Oct 16`), and inline Quasar `ui.date` dropdown trigger.

### 5.3 Handpicked Lodging Showcase Card
* **Header:** Icon + Title + Total Stays badge + `<` and `>` chevron navigation.
* **Pills Row:** `flex-nowrap overflow-x-auto gap-1.5 mb-3 flex-shrink-0`.
* **Card Frame:** `bg-white rounded-2xl overflow-hidden border border-stone-200 shadow-sm mb-4 flex-shrink-0`.
* **Image Banner:** `h-44 object-cover` with gradient and price pill (`$650 / night`).
* **Body:** Setting badge, selection status badge, "Why Chosen" callout box (`bg-orange-50/60 border border-orange-100 p-2.5 rounded-xl`), amenities pill list.
* **Footer:** `Property Details & Map` dialog button + `Select This Stay` toggle button.

### 5.4 Dining & Activities Cards
* **Border State:** `border border-stone-200 shadow-sm` (unselected) vs `border-2 border-emerald-500 shadow-md ring-1 ring-emerald-200` (selected).
* **Slots/Assignments:** Explicit slot badges (e.g. `✓ Selected for Day 1 - Dinner`, `✓ Selected in Itinerary`).
* **Action Footer:** Modal detail link (`Details & Menu`, `Details & Info`) + Selection toggle (`Select Restaurant`, `Selected in Plan`).

---

## 6. CSS & Framework Architecture Best Practices

When building complex agentic UIs with **NiceGUI + Quasar + Tailwind CSS**, adhere to the following layer separation:

1. **Use Tailwind CSS For:**
   * Box model geometry (`p-4`, `m-2`, `gap-3`, `w-full`)
   * Visual aesthetics (`rounded-2xl`, `shadow-md`, `border`, `bg-gradient-to-r`)
   * Typography styles (`text-sm`, `font-extrabold`, `tracking-tight`)
2. **Use Quasar Props For:**
   * Built-in interactive states (`unelevated`, `dense`, `outline`, `round`)
   * Icon assignment (`icon="place"`, `icon="event"`)
   * Native dialog/menu bindings (`ui.menu()`, `ui.dialog()`)
3. **Use Scoped `<style>` For:**
   * Viewport-level calculations (`height: calc(100vh - 58px) !important;`)
   * Custom scrollbars (`::-webkit-scrollbar`, `scrollbar-width: thin;`)
   * Flex child shrink overrides (`.canvas-scroll-container > * { flex-shrink: 0 !important; }`)
   * Material icon font family enforcement.

---

## 7. Pre-Release QA Verification Checklist

Before deploying or pushing UI updates, verify the following:

- [ ] **Viewport Fit:** At 900px, 1080px, and 1440px viewport heights, does the entire page stay strictly within `100vh` without outer page scrollbars?
- [ ] **Dual Scroll Independence:** Does the left chat scroll independently from the right canvas?
- [ ] **Flex Shrink Check:** Are all cards in the right canvas rendered at their natural height without any 4px vertical compression?
- [ ] **Top Banner Border:** Is the top line, rounded corners, and shadow of the top hero banner completely visible without clipping?
- [ ] **Button Contrast:** Are all buttons legible (specifically green WhatsApp button and orange/emerald action buttons)?
- [ ] **Popups & External Links:** Do all "Details & Map" buttons launch dialogs, and do Google Maps / Menu links open cleanly in new tabs?
- [ ] **Reactive Re-calculation:** When selecting different stays or excursions, does the grand total budget recalculate immediately?
- [ ] **Code Quality Gates:** Zero errors on `pytest`, `ruff check`, `ruff format --check`, `mypy`, and `bandit`.
