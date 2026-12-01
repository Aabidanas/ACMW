---
name: ShadeShift
description: A warm architectural atlas for sunlight-aware walking in Business Bay.
colors:
  forest: "#35451f"
  deep: "#24351a"
  shade: "#426b35"
  amber: "#f0b653"
  amber-dark: "#95651b"
  ivory: "#f7f1e7"
  sand: "#e8d8c3"
  paper: "#fcf8f0"
  field: "#fffdf7"
  grey: "#b8b7ae"
  ink: "#20241d"
  muted: "#64695d"
  line: "#d9d2c3"
  map-wash: "#f3e6d3"
  floating-surface: "#fcf3e6e8"
typography:
  display:
    fontFamily: "Manrope, 'Segoe UI', sans-serif"
    fontSize: "clamp(38px, 3.7vw, 65px)"
    fontWeight: 600
    lineHeight: 1.12
    letterSpacing: "-0.04em"
  headline:
    fontFamily: "Manrope, 'Segoe UI', sans-serif"
    fontSize: "42px"
    fontWeight: 550
    lineHeight: 1.15
    letterSpacing: "-0.04em"
  title:
    fontFamily: "Manrope, 'Segoe UI', sans-serif"
    fontSize: "32px"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "-0.04em"
  explorer-heading:
    fontFamily: "Newsreader, Georgia, serif"
    fontSize: "40px"
    fontWeight: 500
    lineHeight: 1.05
    letterSpacing: "-0.03em"
  explorer-action:
    fontFamily: "Newsreader, Georgia, serif"
    fontSize: "24px"
    fontWeight: 550
  explorer-verdict:
    fontFamily: "Newsreader, Georgia, serif"
    fontSize: "34px"
    lineHeight: 1.1
    letterSpacing: "-0.02em"
  body:
    fontFamily: "Manrope, 'Segoe UI', sans-serif"
    fontSize: "15px"
    lineHeight: 1.85
  label:
    fontFamily: "Manrope, 'Segoe UI', sans-serif"
    fontSize: "10px"
    fontWeight: 700
    letterSpacing: "0.16em"
rounded:
  field: "7px"
  action: "8px"
  places: "12px"
  surface: "14px"
  dialog: "16px"
  pill: "100px"
  explorer-action: "40px"
  explorer-field: "9px"
  explorer-outcome: "25px"
  explorer-dial: "26px"
spacing:
  space-1: "4px"
  space-2: "8px"
  space-3: "12px"
  space-4: "16px"
  space-6: "24px"
  space-8: "32px"
  space-12: "48px"
components:
  button-primary:
    backgroundColor: "{colors.forest}"
    textColor: "{colors.paper}"
    rounded: "{rounded.pill}"
    padding: "13px 24px"
  button-primary-hover:
    backgroundColor: "{colors.deep}"
  button-secondary:
    backgroundColor: "{colors.ivory}"
    rounded: "{rounded.pill}"
    padding: "12px 21px"
  button-secondary-hover:
    backgroundColor: "{colors.sand}"
  button-find:
    backgroundColor: "linear-gradient(105deg,#65723e,#46552a)"
    typography: "{typography.explorer-action}"
    rounded: "{rounded.explorer-action}"
    padding: "14px"
    width: "100%"
  time-field:
    backgroundColor: "#fff9efb8"
    textColor: "{colors.ink}"
    rounded: "{rounded.explorer-field}"
    padding: "10px 8px"
  sample-card:
    backgroundColor: "{colors.paper}"
    rounded: "{rounded.surface}"
    padding: "23px 22px 15px"
---

# Design System: ShadeShift

## Overview

**Creative North Star: "The Living Architectural Atlas"**

ShadeShift presents Dubai as a warm architectural model: ivory ground, sandstone building masses, olive lettering and fine forest routes. The visual world follows the owner's architectural reference. Open space and large, closely tracked Manrope headlines give the homepage city room to breathe. The explorer carries this warmth into a full-bleed real map, with translucent planner, outcome and time surfaces floating within the same cartographic atmosphere.

Depth comes from real geographic geometry and restrained paper elevation. The illustrative canvas uses supplied building heights, while unknown heights remain flat and grey. The operational Leaflet map pairs restrained Newsreader headings and verdicts with Manrope controls and explicit uncertainty. The explorer reference excludes decorative palm leaves; the implemented map remains the visual subject. Geographic meaning, readable route comparisons and credible status copy take priority over decorative statistics.

**Key Characteristics:**

- Warm ivory and sandstone with olive type and forest actions.
- Real district geometry, supplied heights and shallow paper surfaces.
- Self-hosted Manrope throughout, with Newsreader for explorer headings, primary route action and verdict.
- Seamless warm floating map surfaces and tabular journey measurements.
- Sunlight, shade and unknown exposure distinguished by text and pattern.

## Colors

The palette pairs architectural warmth with restrained botanical greens; sunlight supplies the amber accent.

### Primary

- **Atlas Forest** (`forest`): primary actions, wordmark detail, alternative routes and key headings.
- **Deep Olive** (`deep`): stronger action hover, wordmark, night exposure and highest-emphasis green text.
- **Building Shade Green** (`shade`): route markers and map shade outlines. Exposure-strip shade uses a lighter sage fill, while the map uses a pale green polygon fill; these are contextual encodings, not interchangeable action colors.

### Secondary

- **Sunlight Amber** (`amber`): sunlight segments and time-slider thumbs. Hatching distinguishes assumed sunlight from modelled sunlight.
- **Ochre Ink** (`amber-dark`): uncertainty status text and keyboard focus outlines.

### Neutral

- **Warm Ivory** (`ivory`): continuous page and map ground.
- **Sandstone** (`sand`): material warmth, text selection and secondary-action hover.
- **Paper Cream** (`paper`): cards, map controls, planner and dialog.
- **Field Ivory** (`field`): origin/destination field group and suggestion surfaces.
- **Unknown Stone** (`grey`): building footprints without known heights.
- **Charcoal Olive** (`ink`): body text and field values.
- **Quiet Olive Grey** (`muted`): supporting labels, captions and provenance.
- **Paper Edge** (`line`): dividers and control borders.
- **Map Parchment** (`map-wash`): explorer workspace and Leaflet ground beneath geographic layers.
- **Translucent Parchment** (`floating-surface`): explorer-scoped surface token; actual planner, result and dial surfaces use individual warm translucent gradients.

**The Meaning Before Color Rule.** Pair exposure colors with labels, hatching or line styles. A green alternative is not evidence of a confirmed shade benefit.

## Typography

**Display Font:** Manrope, with Segoe UI and sans-serif fallbacks on the homepage; Newsreader, with Georgia and serif fallbacks in the explorer.
**Body Font:** Manrope, with the same fallbacks.

**Character:** Manrope preserves the homepage’s soft geometric clarity and the planner’s precise labels and measurements. Newsreader gives the explorer’s heading, map title, primary route action and verdict an editorial rhythm. Both variable fonts are served locally from `ShadeShift-Feasibility/frontend/src/assets/fonts/`, with source records and OFL licences alongside them. The explorer stylesheet loads after the shared design stylesheet; these serif roles do not change homepage typography.

### Hierarchy

- **Display:** the frontmatter's responsive headline role; mobile uses a smaller viewport-based range and slightly looser leading.
- **Headline:** section-level editorial headings; these reduce on tablet and mobile.
- **Title:** the shared Manrope title role belongs to the homepage system. The explorer planner uses the separate serif heading role; its mobile size is 38px and desktop size is 40px. The map title uses Newsreader at 32px, reducing to 29px on mobile.
- **Explorer action and verdict:** the serif action rises to 25px on mobile; the verdict uses 34px on desktop and 32px on mobile. Controls, supporting copy, range labels and route figures stay in Manrope.
- **Body:** the narrative paragraph role, with a maximum measure of 55ch in the pilot section. The hero description is larger; operational copy is denser and adapts at the mobile breakpoint.
- **Explorer measurements:** route names and sunlight shares use 14px, walking durations use 16px, and the expandable percentage explanation uses 14px with 1.75 leading. At widths through 1100px, route names and durations reduce to 13px and 15px. Formula and breakdown-table text use 13px.
- **Label:** spaced section captions. Uppercase is reserved for short category, location and time labels; input labels and explanatory copy retain normal case.

**The Numbers Stay Legible Rule.** Keep tabular numerals for times, durations, coordinates and sunlight ranges. Preserve units and uncertainty wording beside the figure.

## Layout

Use generous outer gutters and clear regions rather than enclosing every idea in a card. The desktop header balances the wordmark, central navigation and a pill action. Repeated panels use the spacing primitives above; component-specific padding remains tuned to density.

The homepage places copy beside a broad architectural canvas with a narrow insight rail and horizontal time/fingerprint controls. Its feature row becomes stacked divided articles on mobile. The pilot narrative uses two columns before stacking. These compositions are surface-specific; new screens inherit the material and spacing language rather than copying the hero.

The explorer places a full-size, absolutely positioned Leaflet map beneath a desktop workspace grid. The header is 76px high; the workspace grows with its content and has a minimum height of `max(640px, calc(100dvh - 76px))`. Its columns are `344px minmax(0, 1fr) 380px`, with 24px gaps and padding of `24px 28px 124px 24px`. The planner occupies the first column and the outcome the third; both participate in normal page flow, with visible overflow and no nested panel scrollbars. Expanded explanations increase the page height. Between 1001px and 1100px, the side columns are 300px and 310px, with 18px gaps and 15px horizontal padding. Core location fields, timing, detour limit and submit action remain in the form; optional current-location, example and map instructions sit inside “Location tools & map selection.” The submit button is in normal flow.

At 1000px and below, the workspace stacks map, planner, then outcome. Between 721px and 1000px, the map uses 63dvh with a 480px minimum; panels are centred with a 650px maximum width and 20px outer margins. At 720px and below, the map minimum is 460px and panels use 12px outer margins; the header is 74px high. Panels have no height limits and keep visible overflow. Planner collapse remains available on mobile. Homepage breakpoints and compositions stay intact.

Route fitting measures actual heading, lower controls and planner/outcome bounds. It reserves lateral space when the map panel is absolutely positioned, so stacked panels below the map do not consume map width. Noninteractive map panes and the atmosphere wash remain pointer-safe; named building labels and map selection remain interactive.

## Elevation & Depth

Paper panels float lightly above the geographic ground. Explorer panels use individual cream-to-sand translucent gradients, pale borders and backdrop blur (planner 9px, outcome 10px, dial 8px); the map wash is pointer-transparent. Mobile panels remove backdrop blur and join the stacked page flow. Dividers and subtle tone changes organise flat content; the hero's real extruded footprints provide the strongest depth. Building faces use different sandstone tones, water uses muted sage and calculated shadow polygons are translucent. The canvas is an architectural view, while the explorer remains the navigable geographic map. No raster illustration ships as a substitute for those geometries.

### Shadow Vocabulary

- **Paper elevation:** `0 12px 32px #53452c16`; comparison cards, time controls, suggestions and Leaflet zoom controls.
- **Explorer floating elevation:** `0 18px 48px #725b3520`; planner, outcome and scrubber share this explorer-scoped shadow.
- **Primary hover:** `0 4px 14px #35451f20`; raised emphasis for pill actions on hover.
- **Dialog elevation:** `0 20px 80px #24351a33`; the explanation dialog above its dark olive translucent backdrop.

**The Honest Height Rule.** Extrude only supplied heights. Unknown-height footprints stay flat and visually distinct; depth never supplies missing geographic evidence.

## Shapes

The system mixes soft paper rectangles with fully rounded primary and secondary homepage actions. Explorer submit buttons use a long pill silhouette. The desktop planner uses asymmetric corners (48px 70px 42px 32px); mobile replaces these with a 30px radius. Results use a 25px radius and the desktop scrubber 26px, reducing to 20px on mobile. Origin/destination fields share a softly rounded outer group; letter markers, route endpoints and slider thumbs are circles. Thin borders and fine dividers establish boundaries without heavy outlines. Fingerprint strips clip continuous segments into a single bar; hatching carries uncertainty within that silhouette.

## Components

### Buttons

Confident, quiet controls with clear action hierarchy. Primary homepage and header actions pair forest fill with paper text and simple inline arrow icons. Secondary homepage actions use ivory fill and a muted olive border; hover warms to sandstone. The explorer’s full-width submit action pairs a muted olive gradient with Newsreader and a 52px minimum height. Its hover becomes a solid darker olive. Shared homepage action styling remains unchanged. Small utility actions use bordered paper rectangles. Text actions use a fine underline and an arrow.

Hover changes background or underline. Keyboard focus uses a visible ochre outline (3px) with offset (4px). Disabled controls reduce opacity and use a default cursor; busy submit states retain a spinner and textual progress. Standard button transitions last 180ms with ease-out. Reduced-motion preferences remove transitions, animations and smooth scrolling.

### Chips

Coverage chips are small bordered paper labels. Shared result badges use pale green or pale ochre backgrounds with explicit state wording, including “No route recommendation.” Inside the floating explorer outcome, the badge becomes compact ochre text without a filled background. They communicate status rather than functioning as filters. Do not replace uncertainty text with a success-colored badge.

### Cards / Containers

Cream paper containers use the surface radius and shared paper elevation for over-map material. The sample comparison has a thin divider under its place names and a pale sage alternative row. The solar card uses three columns separated by fine rules. The explorer planner is one translucent continuous region with section dividers rather than a stack of elevated cards. The separate outcome shows calculated walking durations, each route’s estimated sunlight share and sunlight ranges above a pale sage serif verdict. Status, access gaps, deadlines and evaluated departure/arrival stay visible; “Exposure & route details” expands the full route summaries, fingerprints, longest sunny stretches, ten-minute comparison, data limits and departure controls. No-feasible and uncertain states keep their actual status wording. Error and loading containers use contextual warm or pale green fills with explanatory copy and recovery controls when available.

### Calculated Sunlight Comparison

The headline compares estimated sunlight durations under the assumed-sun rule: `(shortest sunlight − alternative sunlight) ÷ shortest sunlight × 100`. Each route’s “% sun” divides its own estimated sunlight duration by its own walking duration. Use full-precision durations for calculations, then round the headline and shares to whole percentages with an approximation mark. A negative reduction is labelled “more”; a reduction rounding to zero becomes “About the same estimated sunlight.” These are computed results, never a fixed sample claim.

Suppress the reduction when the baseline estimate is zero, either route is missing or has missing/invalid exposure or walking data, or structural unmodelled exposure is present. No-feasible arrival/departure states retain their deadline/window verdicts. Ineligible route shares read “Partial estimate.” Preserve the actual recommendation status beside the estimate. For a displayed percentage outside `improvement_found`, the immediate caveat reads “Includes assumed sunlight. The shade advantage remains uncertain.”

The native “Why this percentage?” disclosure (or “Why no percentage?” when ineligible) has a 14px summary and a 44px minimum height. It explains the formula, full-precision calculation versus rounded values, modelled/assumed/total sunlight breakdown, each route’s denominator, unknown-height sunlight assumptions, ranges and unverified building heights, sidewalks and entrance access. It identifies a difference driven by assumed-sun sections when applicable. Overlapping ranges retain uncertainty; conditional model bounds do not become a guaranteed shade benefit. “Exposure & route details” remains a separate disclosure for the full route controls and fingerprints.

### Inputs / Fields

Origin and destination form one grouped control with visible From/To labels, circular A/B markers, name input, coordinates and mapped-access notes when returned. A circular swap button crosses the internal divider. Search suggestions are paper dropdowns with pale green hover. Explorer date/time fields use translucent warm ivory, fine warm borders and 9px corners; the timing selector uses 12px corners. The location group uses 23px corners. Date/time fields and selects retain native controls. On mobile, key inputs use 16px text and larger hit areas. A shared focus outline makes keyboard position explicit; validation and unsupported conditions appear in adjacent text.

### Navigation

The lowercase `shadeshift.` wordmark is bold, closely tracked Manrope. Desktop navigation is plain text, with a short forest underline for the current Home item and green hover. The right pill opens the explorer and identifies Business Bay inside it. A focus-revealed skip link leads to the active main content. On mobile the central links are hidden; the explanation remains accessible through the homepage action.

### Sun Dial

An amber thumb and warm horizontal track make selected time tangible. The homepage includes labelled ticks, selected UAE time and a fixed sample date; the explorer dial expands from a button showing time and shadow status. It floats along the bottom of the map in a broad warm translucent surface; mobile keeps it inside the map above attribution. Calculation and unsupported states remain textual. Selected times trigger actual shadow requests and route calculations; stale results do not remain presented as current.

### Journey Fingerprint and Map Routes

The continuous exposure strip uses amber sunlight, sage shade, deep night and hatched unknown segments. Amber hatching denotes assumed sunlight under unknown building heights; neutral hatching denotes unmodelled exposure. Legends and explanatory text preserve this distinction. The map and architectural view draw the shortest path as an amber dashed line and the alternative as a solid forest line. Circular walking-access markers identify mapped path points without inventing an entrance connection. Building popups retain height, source, estimated-height and field-verification information.

## Do's and Don'ts

### Do:

- **Do** use warm ground, paper surfaces and forest actions consistently across presentation and map controls.
- **Do** preserve exposure ranges, unknown categories, access gaps, unsupported states and null recommendations beside their visual summaries.
- **Do** use real footprints and supplied heights for architectural depth, leaving unknown heights flat.
- **Do** retain keyboard focus, labels, responsive input sizing and reduced-motion behavior.
- **Do** keep geographic attribution and height provenance visible.
- **Do** scope the serif typography and floating parchment treatment to the explorer, preserving the homepage system.
- **Do** retain full route and exposure controls in the expandable details surface.
- **Do** keep computed percentages beside their status and assumed-sun caveat, with readable reasoning available in the disclosure.
- **Do** let planner and outcome expansions grow the page instead of introducing inner panel scrolling.

### Don't:

- **Don't** present an evaluated alternative as a confirmed shade improvement when sunlight ranges overlap.
- **Don't** turn the solar-state card into weather observations or add deferred weather panels.
- **Don't** draw invented pedestrian connections or use decorative geometry as navigational evidence.
- **Don't** replace assumed-sun or unmodelled hatching with an undifferentiated solid exposure bar.
- **Don't** add browser chrome or a raster city illustration to the implemented website.
- **Don't** add decorative palm leaves to the explorer or replace the real map with reference artwork.

Desktop outcome cards reserve96px of grid margin beneath their content so expanded explanations clear the full dial. This is layout reservation, not an internal scroller.

### December 1 compact explorer controls

Owner-directed refinement: a persistent `.map-tools-column` groups the compact time slider above the results, sharing their width. The legend uses a single bottom row and horizontal scrolling on narrow screens. Desktop map controls sit to the left of the stack. The result exposure disclosure contains only the route comparison and stretch controls; percentage explanation, fingerprint, long prose and data-limits disclosure are removed. This supersedes earlier documentation of those result UI sections. Compact uncertainty/access/arrival notices remain.

December1 update: owner removed the entire remaining Exposure & route details section, including stretch controls. Desktop workspace is constrained to viewport height, with shorter-screen spacing. Tested1440×900 and1280×720: document height equals viewport height; legend and submit stay visible, including arrival inputs at720. Mobile keeps its stacked layout. This supersedes prior result-detail/Show stretch UI descriptions.

December1 owner-directed removal: removed Walking access point distance labels from origin/destination fields and the planner prototype/unverified footer. Removed homepage Journey Fingerprint and Sun & shadows panels from the second screenshot. Time scrubber, real map/route calculation, attribution, About information and route-specific uncertainty/error states remain.19Node tests and production build passed; browser confirmed all four removed UI elements absent after a real sample calculation, with no console errors.

December1 practical trade-off rule: owner requested replacing the generic no-recommendation UI message with a simple algorithm. `assessWalkingTradeoff` evaluates the displayed shortest/alternative pair: worthwhile requires≥60s and≥15%less estimatedsun, and savedsun seconds≥extra walking seconds. These are initial product-preference thresholds, not scientifically validated comfort/safety thresholds. Full-route missing/structuralunknown exposure returns insufficient-data; zero baseline keeps shortest; infeasible/deadline/detour states remain blocked. Decision confidence is separate: if more than half of either estimate comes from unknown-height assumedsun, show lowconfidence. API's model-conditioned status/null recommendations remain unchanged; this frontend heuristic compares routes at the same departure, not the whole waiting-time/departure objective. Real noon sample shows Worth the extra walk · estimated,4.3minless estimatedsun for0.5minextra walking, lowconfidence.21frontend tests and production build passed; real browser sample/720px layout passed after transient busy-engine reload. No backend/data changes.

December1 single-message decisions: owner requested only one concise result message and no explanation paragraphs. Results retain numeric route comparison and one verdict; removed duplicate badge, confidence/reason paragraphs and access/arrival prose from this panel. Matching LineString coordinates within1e-7degrees yield Same route—keep the shortest after feasibility checks. Distinct routes with sunlight and walking differences both under3seconds yield No difference—keep the shortest; rounded equality alone is not used to claim identical geometry. Other worth/shortest/incomplete/infeasible decisions remain. Confidence and backend uncertainty are retained in data/compact hover information, not paragraphs.22Node tests and production build passed. Exact screenshot journey Executive Tower M→Muhammad Iqbal Restaurant,2026-12-01T14:41+04:00,10mindetour reproduced11.3min/55%sun onbothroutes; initial livecheck had no extra paragraphs or console errors.

December1 percentage/status correction: owner clarified that the percentage summary must remain, while practical statuses should be small amber sans-serif text. Restored compact olive summary with sun icon and actual extra walking/estimated percentage change (sample+0.5min for≈51%less estimateddirectsunlight). All decisions—including Not enough data to judge—now use12px Manrope amber text without a large serif status box. Same/no-difference/infeasible/missing-data cases do not fabricate a percentage summary. No explanation paragraphs restored.22Node tests and production build passed; real sample browser confirmed percentage,12pxamberstatus,no page overflow at720px and no console errors.

December1 planner-spacing polish: owner requested slightly more breathing room without enlarging the map overlay. Increased field padding and small group gaps; planner width remains344px at1280px. Short-screen arrival mode keeps compact spacing so submit and legend still fit. Production build passed;1280×720 browser check confirmed pageheight720,departsubmitbottom554,arrivesubmitbottom651 andlegendtop658. CSS-only change; no engine/data changes.

December1 route hover: shortest/alternative result rows now subtly highlight their respective mapped geometry on pointer hover or keyboard focus. Highlight uses a pointer-transparent SVG emphasis layer at9px, retaining amber dash/forest identity; clearing hover/focus restores the map. No rerouting/API calculation or map refit is triggered, and emphasis is tied to its result view to avoid stale routes.22Node tests and production build passed; browser keyboard focus verified amber/green9px paths and zero emphasis paths after blur, with no console errors.


## Optional walk playback

The existing comparison panel includes a compact Animate walk button. Controls expand only after activation. The original generated rounded figure follows the real timed route geometry using fractional pixel positioning. Its colour reflects the same predicted exposure as the textual readout: amber for modelled sunlight, olive for shade, charcoal for unknown/night. The gentle gait pauses without restarting its phase. Reduced-motion preference uses manual steps without gait or colour transitions. Existing map-time preview and layout remain unchanged.

Planner heading refinement: Plan a walk uses the existing self-hosted Newsreader at650weight, optical sizing, -.025em tracking and deep olive #24351a. Existing responsive sizes and surrounding layout stay intact.

Navigation and Find my route use restrained230ms glass-like hover/focus feedback. Warm translucent highlights sit behind the label; the route action lifts1px on fine-pointer hover. Keep the active underline, contrast, dimensions and existing behavior. Touch has no sticky hover treatment, and reduced-motion mode keeps immediate static feedback.


## Night map

The displayed shadow response's night state controls the explorer palette. Slate #273640 ground, dark water and muted blue-grey building vectors distinguish night. Routes brighten to amber #f4b85e and sage #c3d8a0. Cream panels remain familiar and the map-time control shows a crescent moon alongside the existing night status. Recolour existing vectors without camera movement. Daylight/unsupported/pending states retain the daylight palette. Reduced-motion rules remove the background fade.

Detour spacing: keep16px below the slider on short desktop layouts and18px otherwise. The route action uses relative positioning with bottom:auto, avoiding the old sticky button's inherited10px upward offset.

Header navigation: use the ShadeShift logo as the home link. The explorer has no redundant Home or Explore Routes control. The homepage retains Explore Routes. Preserve homepage content and routing controls.

Coverage label: opaque warm white #fffdf7, dark olive #35451f,11px semibold text and6px corners. It remains readable on both daytime and nighttime maps.

Time-availability feedback uses a dismissible warm-paper notice over the map, with a sun/moon icon, plain-language reason and a shortcut to the time slider. It does not block the planner or impersonate a browser alert. Current website tagline: Beyond the shortest route.

Explorer header: a compact sun/cloud/moon icon and sky label sit beside UV max today, above the map-time column. Label the daily forecast maximum clearly and include Open-Meteo attribution. The current-day badge stays independent of the selected map time and shows unavailable rather than fabricated values if fetching fails.

Normal-zoom desktop explorer: at widths>=1001px use a68px header,310px planner and342px controls column, with22px gutters and a31px planner heading. At1001-1100px use280px/300px side columns. Compact arrival form spacing keeps controls and bottom legend within a623px-tall viewport. Apply actual responsive dimensions rather than CSS zoom or scaling the map. Homepage/mobile dimensions stay unchanged.
