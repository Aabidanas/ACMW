# ShadeShift — Master Project Context

> Read this document before making architectural decisions, writing code, modifying the UI, or preparing competition deliverables. This is the shared source of truth for the project and its AI coding sessions. Update it when important decisions change; do not silently override it.

**Project:** ShadeShift  
**Tagline:** Beyond the shortest route  
**Track:** Smart Cities / Urban Mobility  
**Event:** Hack After Hours 2026 — ACM-W, BITS Pilani Dubai Campus  
**Team:** LaunchPad: Aabid Anas (backend/integration) and Jay Rana (frontend). On December 1 the owner confirmed two members and reported that organisers accepted this exception. This supersedes earlier three-person plans; no third member is assigned. AI sub-agents still require explicit authorisation.  
**Pilot:** Full mapped Business Bay community 346, Dubai, UAE; 6.5748 km² from OSM relation 18471755. This is a mapped reference boundary, not cadastral certification. See the executed district report for coverage and unsupported cases.  
**Submission deadline:** December 1, 2026, 08:00 UAE time (UTC+4).

**Last reconciled:** December 1, 2026, for header conditions, time notices, tagline and GitHub handoff. Earlier dated implementation records remain historical.

### Current handoff at a glance

December 1 normal-zoom desktop layout: owner supplied a1365x623 screenshot at90% browser zoom and requested those compact proportions at100%. Desktop explorer now uses68px header,310px planner and342px time/results column with proportionately smaller padding/typography. No browser/CSS zoom or whole-page transform introduced; mobile and homepage retain their existing layout. Empty location-note spacing was removed and arrival-only form spacing tightened. Build passed; browser at1365x623 confirmed page height623, departure button bottom500px, arrival button bottom545px above legend562px, and expanded animation results bottom571px. No console errors. Route/solar calculations and controls remain intact. Owner explicitly authorised publishing this layout and its documentation to GitHub.

December 1 publication: owner explicitly authorised uploading the optional forecast badge, time-availability notices, Beyond the shortest route tagline, tests and source/usage documentation. Latest executed checks:99Python tests,30frontend tests, production build and background browser checks. Geographic assets, caches and dependency folders remain excluded.

December 1 optional header conditions: owner explicitly requested today's UV and sunniness above map time, superseding the deferred-weather scope only for this small informational badge. Added /api/conditions with Open-Meteo current cloud_cover/is_day and today's uv_index_max at a fixed Business Bay reference point. The badge labels UV as today's forecast maximum, not instantaneous UV or observations; sky wording is a documented cloud-cover heuristic. Data follow actual Dubai date/time, independent of selected map date. Provider calls cache15minutes with60second failure backoff and a nonblocking lock separate from the routing engine. Wrong dates/stale or invalid data produce unavailable states, not invented values. Source attribution link accompanies the data. Badge is explorer-only to sit above the time panel. No wind/air quality or weather-based routing added.99Python tests,30frontend tests and build passed; real endpoint returned today's forecast and browser confirmed historical map-date independence and390px header fit with no errors. Restarted localhost as one worker to load the endpoint.

December 1 time notices and tagline: owner requested a popup that explains time-related shade-routing unavailability. Added dismissible, nonmodal notices: nighttime explicitly says no direct sunlight and shortest-walk routing remains available; unsupported low-sun daylight says the shadow model cannot support that time. Unsupported samples during a walk explain departure-time changes. Change map time opens/focuses the existing slider without silently changing the time. Daylight clears the notice, live-clock minute ticks do not reopen a dismissed live-mode notice, and duplicate map warnings were removed. The owner also changed the main website tagline to Beyond the shortest route; homepage hero/footer and current product/README branding updated.30frontend tests and production build passed; background browser verified low-sun/night/daylight, dismissal and time-control focus. API/model constraints remain unchanged.

December 1 partial-percentage clarification: owner reported Not enough data to judge and missing percentages on a45/50minute partial journey. Structural unmodelled_path_time_s suppresses a whole-route point estimate/reduction by design, independently of night/visual changes. Route rows now display conservative whole-walk sunlight percentage ranges from sun_time_bounds_s divided by walking duration, rounded outward; no invalid/missing bound becomes a fabricated percentage. Partial decision copy is Shade benefit unclear—keep the shortest. Existing insufficient_data decision, null API recommendations, playback fallback and no single reduction claim for incomplete coverage remain unchanged.29frontend tests and build passed; retained real partial-route report checked with percentage labels and null reduction preserved. Owner explicitly authorised publishing this update to GitHub.

December 1 header/coverage correction: owner removed the redundant Explore Routes button from the explorer, then removed the Home link because the logo already returns home. Explorer header now shows the home-linked ShadeShift logo only; the homepage retains its Explore Routes action. Coverage label uses opaque warm white with dark olive text for readable6.57km² coverage in day/night. Production build passed; background browser verified logo-to-home and homepage-to-explorer navigation, absent redundant links and opaque label colours. This supersedes the earlier two-link navigation decision.

December 1 final navigation simplification: owner removed How It Works and Urban Impact header tabs, retaining only Home and Explore Routes. The route button now consistently reads Explore Routes and marks its active page. Existing homepage content and explanation dialog remain available outside the removed navigation tabs. Production build and background browser Home/explorer switching passed.

December 1 night/hover publication: owner explicitly authorised pushing the completed night map, planner spacing fix and glass hover feedback. README, design reference and map guide describe the implemented behavior and existing verification. Includes no dataset/cache uploads, backend changes or new accuracy claims.

December 1 nighttime map and spacing: owner authorised the proposed night palette and requested more space between detour slider and Find my route. Night mode follows the displayed shadow result state, not a fixed clock hour. Existing map vectors switch to slate ground, dark water and muted buildings, with brighter route colours, cream controls, a moon icon and the existing Night/no-direct-sunlight label. Pending/unsupported shadow results do not invent night state. Existing layers recolour in place without camera or routing changes. Fixed an inherited bottom10px offset on the route button that had pulled it toward the slider; actual slider-to-button gap now16px on a720px desktop and18px on mobile. Arrival submit bottom648px remains above legend top658px; page height stays720px.27frontend tests and build passed. Background browser checked day/night switching, selected22:00 and mobile width with no console errors.

December 1 hover refinement: owner requested smooth minimal glass-like feedback on Find my route and Home/How It Works/Urban Impact. Added230ms warm translucent highlights, a restrained1px lift on the enabled route action, and matching keyboard-focus feedback. Active navigation underline and existing layout/actions remain intact. Pointer hover is limited to fine pointers; disabled controls do not animate. Reduced-motion preference removes transitions/movement. Production build passed; background browser verified focus glass styles, no console errors and720px page height with the route action still fitting. No routing/data changes.

December 1 heading refinement: owner requested a bolder, better-looking Plan a walk heading during the GitHub push. Refined the existing self-hosted Newsreader to650weight with optical sizing, slightly more open tracking and deep olive text. Heading size and planner structure remain stable. Build passed; browser confirmed650weight, no heading overflow and no console errors. Animation source/docs were published in8dcd481; this heading and updated design notes follow in the same handoff.

December 1 animation publication: owner explicitly requested pushing the completed walk simulation and necessary documentation updates to GitHub. Source, generated figure, five new playback tests, README, map guide and design/context notes form this handoff. Latest checks:27frontend tests and production build passed, with real-data endpoint/counter checks and background browser checks recorded below. Backend/data paths and ignored geographic files remain unchanged.

December 1 playback refinement: owner requested smoother icon movement and sunlight-dependent colour. Moving marker now uses fractional projected pixel positioning instead of Leaflet's integer rounding; a smaller1.1second gait preserves its phase when paused. Only the figure changes: amber for timed modelled sun, original olive for shade, neutral charcoal for unknown/night; unknown influence is never coloured as known sunlight. Colour transitions take300ms and reduced-motion mode removes them. Background browser confirmed fractional transforms, paused gait, unknown/shade/sun labels and matching marker states at real fingerprint positions, with no console errors.27Node tests and production build passed. Route geometry, timing, counters and other website controls remain unchanged.

December 1 opt-in walk animation: owner requested an extra button without disturbing existing UI, then supplied a rounded human reference and requested theme green. Added Animate walk beneath the existing result status, a generated transparent olive figure, accelerated play/pause/reset/scrubbing/speed controls and timed predicted-exposure readout. Route choice follows the existing practical verdict (alternative only when worthwhile, otherwise shortest; no playback for infeasible states). Geometry interpolation uses the district metric CRS and ordered time-dependent fingerprint. Unknown sections remain unknown, assumed sun has its own counter and incomplete exposure is labelled partial. This is simulation, not live sensor data. It reuses computed exposure and leaves background shadow preview, routing engine, API, planner, hover highlights and map camera unchanged. Playback clears on route changes/close, pauses when hidden or leaving explorer, and reduced-motion mode uses manual30second steps.27frontend tests and build passed; actual sample end-counter245.8579529348seconds exactly matches the engine estimate. Background browser checked pause/reset/scrub, desktop720px fit,390px mobile width and stale-marker cleanup; no console errors.

December 1 pitch redesign: owner explicitly requested the Presentations skill, simple styling and the existing cream/olive theme. Spaces creation returned account destination unavailable twice, so the skill fallback uses local Artifact Tool. Seven slides retain real map imagery, an editable estimated-exposure chart with source notes and visible uncertainty. The PDF packages high-resolution slide renders; the companion PPTX retains editable text/chart. Build sources live under `pitch/`; private render/validation work stays ignored. No app or engine changes.

Submission packaging checks (December 1): repository renamed successfully to `Aabidanas/hah26-LaunchPad` and local origin updated. Seven-page PDF rendered and visually checked; documentation links checked. Python suite passed89 tests using a workspace-local temporary directory (the Windows default temporary directory denied access);22Node tests and production build passed. Runtime code/data paths are unchanged. Source/pitch upload completed in commit `bf91a52`; GitHub contents API verified matching README, PDF and documentation-index blobs. This is repository publication, not app deployment or organiser submission.

December 1 submission packaging: the owner requested repository name `hah26-LaunchPad`, current-source upload, pitch PDF and clearer local/GitHub organization. Technical guides are now in `ShadeShift-Feasibility/docs/`; engine, frontend, scripts and private data paths remain stable. Root README is the entry point; `/pitch` contains the reproducible PDF and speaking notes. Team corrected to Aabid Anas and Jay Rana, with owner-reported approval for two members. Geographic data/cache/handoff ZIPs and temporary QA screenshots remain ignored. Packaging adds no routing or accuracy claims. Repository upload status is recorded in the final handoff.

December1 route hover: shortest/alternative result rows now subtly highlight their respective mapped geometry on pointer hover or keyboard focus. Highlight uses a pointer-transparent SVG emphasis layer at9px, retaining amber dash/forest identity; clearing hover/focus restores the map. No rerouting/API calculation or map refit is triggered, and emphasis is tied to its result view to avoid stale routes.22Node tests and production build passed; browser keyboard focus verified amber/green9px paths and zero emphasis paths after blur, with no console errors.

December1 planner-spacing polish: owner requested slightly more breathing room without enlarging the map overlay. Increased field padding and small group gaps; planner width remains344px at1280px. Short-screen arrival mode keeps compact spacing so submit and legend still fit. Production build passed;1280×720 browser check confirmed pageheight720,departsubmitbottom554,arrivesubmitbottom651 andlegendtop658. CSS-only change; no engine/data changes.

December1 percentage/status correction: owner clarified that the percentage summary must remain, while practical statuses should be small amber sans-serif text. Restored compact olive summary with sun icon and actual extra walking/estimated percentage change (sample+0.5min for≈51%less estimateddirectsunlight). All decisions—including Not enough data to judge—now use12px Manrope amber text without a large serif status box. Same/no-difference/infeasible/missing-data cases do not fabricate a percentage summary. No explanation paragraphs restored.22Node tests and production build passed; real sample browser confirmed percentage,12pxamberstatus,no page overflow at720px and no console errors.

December1 single-message decisions: owner requested only one concise result message and no explanation paragraphs. Results retain numeric route comparison and one verdict; removed duplicate badge, confidence/reason paragraphs and access/arrival prose from this panel. Matching LineString coordinates within1e-7degrees yield Same route—keep the shortest after feasibility checks. Distinct routes with sunlight and walking differences both under3seconds yield No difference—keep the shortest; rounded equality alone is not used to claim identical geometry. Other worth/shortest/incomplete/infeasible decisions remain. Confidence and backend uncertainty are retained in data/compact hover information, not paragraphs.22Node tests and production build passed. Exact screenshot journey Executive Tower M→Muhammad Iqbal Restaurant,2026-12-01T14:41+04:00,10mindetour reproduced11.3min/55%sun onbothroutes; initial livecheck had no extra paragraphs or console errors.

December1 practical trade-off rule: owner requested replacing the generic no-recommendation UI message with a simple algorithm. `assessWalkingTradeoff` evaluates the displayed shortest/alternative pair: worthwhile requires≥60s and≥15%less estimatedsun, and savedsun seconds≥extra walking seconds. These are initial product-preference thresholds, not scientifically validated comfort/safety thresholds. Full-route missing/structuralunknown exposure returns insufficient-data; zero baseline keeps shortest; infeasible/deadline/detour states remain blocked. Decision confidence is separate: if more than half of either estimate comes from unknown-height assumedsun, show lowconfidence. API's model-conditioned status/null recommendations remain unchanged; this frontend heuristic compares routes at the same departure, not the whole waiting-time/departure objective. Real noon sample shows Worth the extra walk · estimated,4.3minless estimatedsun for0.5minextra walking, lowconfidence.21frontend tests and production build passed; real browser sample/720px layout passed after transient busy-engine reload. No backend/data changes.

December1 owner-directed removal: removed Walking access point distance labels from origin/destination fields and the planner prototype/unverified footer. Removed homepage Journey Fingerprint and Sun & shadows panels from the second screenshot. Time scrubber, real map/route calculation, attribution, About information and route-specific uncertainty/error states remain.19Node tests and production build passed; browser confirmed all four removed UI elements absent after a real sample calculation, with no console errors.

- **December1 single-screen refinement:** owner removed the remaining Exposure & route details/Show stretch UI. Desktop explorer now uses viewport-height grid with compact short-screen spacing; legend remains visible without page scrolling. Browser tested1440×900 (pageheight900,legendbottom871) and1280×720 (pageheight720,legendbottom691); arrival controls submitbottom651 also fit at720.19frontend tests and production build passed. Mobile retains responsive stacked layout. No backend/data changes.

- **December 1 compact controls:** owner requested a one-line bottom legend, compact map-time slider directly above/equal-width to results, and removal of Why-this-percentage, data limits and all content under the exposure comparison. Implemented: persistent right-hand controls stack; bottom single-line legend (horizontal scrolling on narrow screens); exposure disclosure retains only shortest/alternative comparison with Show stretch. Percentage math, compact uncertainty/access/arrival states and backend remain intact. UI ten-minute comparison, result fingerprints and departure-list disclosure were removed at owner request; backend functions remain.19Node tests and production build passed; desktop/mobile checks confirmed matching380px/366px widths, one legend row and stretch toggle.

- **Percentage/readability refinement:** route rows now show estimated sunlight share and an actual sunlight-duration reduction; the real noon sample computes50.9%, displayed≈51%, with immediate assumed-sun/uncertainty caveat. Why-this-percentage disclosure shows modelled0.6→0.7min, assumed7.7→3.4min, total8.4→4.1min and full-precision formula. No full-route percentage for structuralunknowns/missingdata/zero baseline; infeasible states retained. Planner and outcome grow in page flow without inner scrollbars; ≤1000px stacks.19frontend tests,production build and desktop/tablet/mobile checks passed. See `outputs/reports/percentage_readability_check.json` under feasibility; no backend/data changes.

- **November 30 blended explorer update:** owner supplied a second reference specifically for the route explorer, requesting seamless panels over the map with no palm leaves. `frontend/src/explorer.css` now supplies full-bleed real map, translucent warm planner/comparison/scrubber, Newsreader serif headings and responsive stacked panels. Result details remain expandable; actual exposure ranges, uncertainty and infeasible states stay explicit. Optional location tools and selection help are grouped. Map fitting avoids absolute desktop overlays and preserves mobile bounds. Production build,17 frontend tests,desktop/mobile browser checks and finish review passed. No backend/data changes in this visual update. Local only.

- **November 30 frontend redesign:** owner explicitly authorized the Impeccable architectural redesign, then reconfirmed sunlight-only and direct code implementation from their reference. Root now opens a homepage; `#explore` opens the preserved React/Leaflet planner. Real footprint/height canvas, live calculated sample, solar state, time scrubber and fingerprint replace invented marketing statistics/weather. Warm ivory/olive Manrope design tokens in `frontend/src/design.css`, product/design docs at root. Route map mounts when visible, refits around overlays on resize, and noninteractive canvas panes no longer intercept named-label clicks. 89 Python tests,17 frontend tests,production build and real HTTP asset check passed. Desktop/mobile and real route/arrival/ten-minute/label interactions checked; independent finish review passed. Details: `ShadeShift-Feasibility/docs/FRONTEND_REDESIGN.md`. Changes remain local and unpushed.

- **November 30 access fix:** bounded 100 m mapped access association replaces 35 m runtime policy; nearby candidates within nearest +25 m are tried without inventing paths or crossing mapped water. Explicit gap warnings; beyond-limit suggestions require selection. GPS accuracy stays 35 m. Same 80 real named-location pairs: graph availability 43/80 before, 71/80 after; nine remain disconnected. This is graph availability, not verified navigation or shade benefit. 89 Python tests, 17 Node tests and build passed; real noon API recovered Trillionaire Residences to Opal Tower with `no_improvement`. See `ShadeShift-Feasibility/docs/ACCESS_ROUTING_FIX.md`. Changes remain local.

- **Implemented:** full mapped Business Bay data package, solar/shadow engine, constrained route comparison, bounded departure search, partial exposure/uncertainty, FastAPI backend and React/Leaflet map connected to real calculations.
- **Latest recorded checks:** 74 Python tests and six frontend Node tests passed; production build passed. Real HTTP and background browser checks passed for the cases described in `ShadeShift-Feasibility/docs/MAP_INTERFACE.md`. Counts of 35, 46 and 73 elsewhere are historical stage results.
- **Latest handoff checks:** the expanded Python suite now passes 83 tests, including nine new archive/integrity cases. A fresh isolated data installation loaded all 957 building features and passed real API/shadow/route smoke checks. This verifies the workflow on the owner's machine; Participant 2 must still check their own environment. Earlier stage counts remain historical evidence.
- **Critical result:** all 15 formerly rejected route/time cases now return partial results. Across the same 27 evaluated cases: 20 uncertain trade-offs, two partial shortest fallbacks and five no-improvements. None establishes a positive sunlight reduction through separated conditional bounds.
- **Still needed:** targeted accuracy/access verification, remaining interaction/device QA, team branch/data handoff, portable setup and pitch/submission preparation. Project source has been pushed to ACMW; no public app deployment, final pitch or organiser submission has been completed by this chat.
- **Communication preference:** brief updates and compact tool output. Keep browser checks in the background; do not show previews or screenshots unless requested.
- **Read next:** `ShadeShift-Feasibility/docs/MAP_INTERFACE.md`, `BACKEND_API.md`, `PARTIAL_EXPOSURE.md`, `DISTRICT_DATA_REPORT.md`. Sections 9 and 13 below provide team ownership, setup, interfaces and handoff details.

## 1. Official competition rules

Source: *Hack After Hours – Participant Guide*, pp. 1–4, supplied by the project owner.

- The project must fit one of four tracks: EdTech / Future of Learning; Accessibility & Inclusive Tech; Smart Cities / Urban Mobility; Future of Work / Productivity.
- Every entry must include a meaningful AI **or** data analytics component central to its functionality. Predictive models, recommendation systems and actionable data-driven insight layers are permitted. An LLM or trained ML model is not required.
- Public datasets, open-source libraries and third-party APIs are permitted with attribution and applicable licence compliance.
- All project code must be written during the event window; pre-built projects are ineligible. All commits must be after the Day 1 kickoff.
- One GitHub repository per team, named `hah26-teamname`; share it with the organisers before the deadline.
- Include a runnable prototype and clear setup instructions.
- Place the pitch deck as a PDF in `/pitch`.
- Never commit API keys, passwords or secrets.
- The README must explain the problem and track, solution and architecture, AI/data component (what it does, why it was chosen, how it was tested), datasets/models/libraries/APIs with credit and licences, and team members and roles.
- The guide specifies pre-formed teams of 3–4. The owner reports organiser approval for their two-member team, Aabid Anas and Jay Rana. This is an owner-reported exception; no independent registration check is claimed.
- The guide heading says November 16–17, but the detailed schedule says November 30–December 1. Use the actual event kickoff and explicit December 1 deadline; confirm any ambiguity with organisers.
- Commits after the submission deadline will not be considered.

### Judging rubric

| Criterion | Marks | ShadeShift strategy |
|---|---:|---|
| Innovation and problem fit | 25 | Solve a recognisable Dubai commuter problem; differentiate through joint departure-time and route optimisation |
| AI/data component | 25 | Real geographic data, solar prediction, exposure analysis and constrained optimisation; show actual evaluation |
| Technical execution | 20 | Runnable, genuinely dynamic, reliable prototype, realistic routes and graceful failure states |
| Impact and feasibility | 15 | Measurable exposure/time trade-offs, limited validated pilot and scalable architecture |
| Pitch and demo | 15 | Moving shadows, interactive time control, transparent journey comparisons and concise live demo |
| **Total** | **100** | |

Pitch: 5 minutes (problem ~1 min, live demo ~2 min, AI/data and testing ~1 min, impact ~1 min), followed by 3 minutes of Q&A.

## 2. Product vision

ShadeShift is a climate-aware pedestrian journey planner for hot cities. Conventional navigation primarily optimises distance or travel time. In Dubai, buildings create shifting shade throughout the day, making the fastest walking route potentially different from the route with the least direct sunlight exposure.

ShadeShift estimates how much direct sunlight a pedestrian would encounter on alternative routes at different times and helps them choose a reasonable route and departure time within their schedule.

Primary users: Metro commuters, office workers, residents, students and tourists who already make pedestrian journeys.

The product answers three questions:
1. Where should I walk? Compare viable routes on a real pedestrian network.
2. When should I leave? Evaluate departures within an allowed time window and arrival deadline.
3. Is the detour worth it? Quantify additional travel time versus estimated reduction in direct sunlight.

Do not position this as a medical safety tool. Shade does not eliminate UV exposure or heat risk. This is an informational planning prototype, not turn-by-turn navigation or a guarantee of safe outdoor conditions.

### Competitive positioning

Shade-based routing is not a world first. Prior research and products include MIT Cooling Path in Dubai, Dubai Shadow Map and other shade-routing projects. Do not claim they lack a feature without checking.

Proposed differentiation: combine time-dependent exposure along the journey, arrival-deadline-aware departure optimisation, maximum detour constraints, continuous exposure analysis and transparent data provenance in an approachable consumer interface.

## 3. Scope and current project status

The owner initially built alone and now has a group of three under the same short deadline. Preserve the working baseline and split responsibility by subsystem. Prefer a polished, demonstrably functional product over additional scope.

The owner has authorised building after reviewing the initial audit, and explicitly selected the full Business Bay district rather than a one-route product. The cached district boundary is OSM relation 18471755 (community 346), area 6.5748 km². Buildings include a 2.2 km buffer supporting solar elevations ≥25° under an explicit 1,000 m height ceiling. JLT/Marina retain earlier small-area audits only; they are not product coverage.

Measured district build: 957 footprint/part features, 93.2% resolved height-field coverage after conservative GBA matching (87.3% feature-area weighted), and a default graph of 1,645 nodes/4,280 directed edges with 95.8% of nodes in the largest component. These numbers are data availability/topology, not field accuracy. About 79.3% of edges follow road-based geometry; all 18 sampled pairs produced screening routes but none connected on separately mapped pedestrian geometry alone. Preserve access, sidewalk-position, height and entrance uncertainty. Current data and executable interfaces live in `ShadeShift-Feasibility/`; see `DISTRICT_DATA_REPORT.md`, `BUILD_STAGE_1.md` and `BUILD_STAGE_2.md` there. Read current executed engine outputs before quoting route/departure benefits; older static example percentages are not hardcoded product values.

Current owner scope is sunlight only. Weather, UV, wind, dust and air-quality panels remain deferred even if listed as optional below. The current team is Aabid Anas and Jay Rana; the owner reports approval for a two-person team. During this handoff the owner identified `Aabidanas/ACMW`; local Git was initialised on `main` and its `origin` linked to that repository. The owner has now explicitly authorised committing and pushing all eligible project files; inspect the current Git history/remote for publication status. Repository submission/naming compliance and the pitch remain outstanding.

Build stage 2 is implemented in `ShadeShift-Feasibility/shadeshift_data/`: solar validation, cached shadow/unknown-influence geometry, time-dependent route exposure, diverse candidate comparison with a hard detour bound, fingerprints and bounded departure optimisation. CLI: `scripts/sunlight_district.py`. Current executed evidence: `PARTIAL_EXPOSURE.md`, `BUILD_STAGE_2.md` and linked JSON/XML outputs. The recorded suite passes 46 tests. Replaying the same 24 cross-district/time cases plus three targeted ground cases now yields 20 uncertain trade-offs, two partial-exposure shortest fallbacks and five no-improvements. All 15 previously unavailable cases return partial exposure; none of the 27 establishes positive improvement through separated conditional bounds. Earlier point-estimate benefits in `ENGINE_EVALUATION.md` are historical, not verified reductions. These are computational functionality checks, not field accuracy validation. The real departure check meets deadline/detour/wait budgets but remains `departure_trade_off_uncertain`.

Exposure semantics: `modelled_sun_time_s` is the known-building-model unshaded proxy, including unresolved-height influence, and is null when structural exposure is incomplete. Applicable sections remain in `partial_modelled_unshaded_time_s`. Fingerprints partition sun/shade/height-unknown/structure-unknown/night without double counting. The shortest baseline is preserved with partial results rather than rejected for unmodelled bridge/tunnel/covered/indoor segments. `sun_time_bounds_s` spans sunlight outside unknown influence to all unknown daylight time included; bounds are conditional on mapped geometry and known-building assumptions, not statistical confidence intervals or field guarantees. `improvement_found` requires baseline lower minus candidate upper >1 second; overlapping results return `trade_off_uncertain`, no recommendation, and a candidate for review. Shade predictions and road/sidewalk alignment remain uncertain. Unknown influence uses a ceiling-bounded envelope, never an assigned missing height or predicted shadow. Default temporal sampling is ≤30 s chunks with centred five-minute buckets. Cold work can be slow; reuse caches and keep loading/stale-response handling in the map stage. A local HTTP API and React/Leaflet map interface now exist; read MAP_INTERFACE.md for checked behavior.

Targeted data remediation: `structure_review.json` holds seven source-way targets (three bridge ways, including two adjacent segments potentially belonging to one crossing, and four covered ways). A validated evidence overlay supports receiver-plane heights relative to local model ground and removal of verified non-public edges. Actual verified deck heights applied: zero; layer numbers and water clearances are not metre heights in the required datum. Twelve sidewalk corridors are prioritised with source IDs and nearby existing mapped paths in `sidewalk_review_queue.json` and `verification_priority.geojson`. A mapped-geometry-preferred candidate strategy uses existing topology without inventing connections. Actual verified sidewalk corrections: zero. Survey/access verification and improved height data remain outstanding; review queues are not completed field verification.

Backend API implemented in `ShadeShift-Feasibility/backend/` with FastAPI/Uvicorn, pinned dependencies and one loaded district/shared shadow cache. Endpoints: `GET /health`, `/api/coverage`, `/api/buildings`, `/api/map-context`, `/api/shadows`, `POST /api/routes/compare`, `/api/departures/optimise`. Read `BACKEND_API.md` for contracts and executed checks. WGS84 lon/lat, metres/seconds, offset-aware timestamps; uncertainty, provenance, fingerprints and null recommendations pass through. Use one server worker; a fail-fast lock returns 503 `engine_busy` rather than queuing heavy calculations, while coverage/health/map context remain available. The implemented map debounces updates, ignores stale responses and retries busy states within a bounded policy. Disconnecting a client does not guarantee CPU cancellation. Latest recorded suite: 74 Python tests plus six Node tests pass. Earlier 13 real-data ASGI checks and three Uvicorn HTTP checks are supplemented by map HTTP and background browser checks. These checks reused cached geography and shadows. No public deployment exists.

### P0 — Required MVP

- Load prepared real building footprints, resolved heights and pedestrian graph for the supported pilot area.
- Interactive geographic map with building shadows calculated from selected date/time.
- Choose origin and destination within supported coverage (map clicks are sufficient; search is optional).
- Compare shortest and shade-aware routes using actual computations.
- Display walking distance, estimated duration, direct-sun duration and shade duration.
- Enforce a maximum additional walking-time constraint.
- Date/time control with dynamic shadow and route updates.
- Arrival-deadline-aware departure optimisation over a bounded set of candidate times, with an explicit earliest departure or departure window.
- Clear out-of-coverage, no-path, no-improvement and missing-data states.
- Basic data provenance, mathematical tests, actual route evaluation, runnable README and pitch PDF.

### P1 — Add only after P0 works

- Journey Fingerprint: contiguous sunlight/shade/unknown segments along the actual route, including longest uninterrupted sun exposure.
- Sun Dial playback (cached time slices), smooth map/route transitions.
- Departure-time exposure chart and time-versus-exposure trade-off view.
- Building inspection popup with height and source.
- Height-sensitivity analysis and route-specific data-quality indication.
- Regional weather, UV, wind, dust and air-quality panel.
- Optional 2.5D building rendering if it does not compromise the core map.

### P2 — Post-hackathon / optional future research

- Citywide or multi-city coverage, automated periodic geographic data refresh.
- Tree canopy, indoor/covered pathways, terrain and complex 3D building geometry.
- Integration with public transit and navigation platforms.
- Sandy-area/land-cover detection, local wind modelling and airborne dust prediction. Regional dust forecasts alone cannot predict a street-level sandstorm. Do not claim otherwise.
- General source-based sun-protection information and official adverse-weather advisories, not personalised medical advice or safety predictions.

### Explicitly avoid

Authentication, Supabase, unnecessary database infrastructure, chatbots, LLM wrappers, expensive photorealistic 3D, full-city coverage before pilot validation, fabricated routes/results, and unneeded multi-page dashboards. Do not add features solely because they sound impressive.

## 4. Data sources and preparation

### OpenStreetMap (OSM) — main geographic source

https://www.openstreetmap.org/  
https://www.openstreetmap.org/copyright  
https://osmnx.readthedocs.io/en/stable/

Download pedestrian graph, building footprints, explicit `height`, `building:levels`, building parts and relevant access/sidewalk/bridge/tunnel/covered attributes where available. OSM height coverage varies. Road centre lines may not accurately represent sidewalk locations. Verify public pedestrian access and connectivity. OSM uses ODbL; retain attribution and assess obligations for derived databases and redistribution.

### Overture Maps — supplementary buildings

https://docs.overturemaps.org/getting-data/  
https://docs.overturemaps.org/schema/reference/buildings/building/

Inspect actual height/floor count coverage and source metadata. It may overlap with OSM and is not necessarily independent corroboration. Verify release-specific licences.

### GlobalBuildingAtlas (GBA) — fallback estimated heights

https://github.com/zhu-xlab/GlobalBuildingAtlas  
https://huggingface.co/datasets/zhu-xlab/GBA.LoD1  
https://huggingface.co/datasets/zhu-xlab/GBA.ODbLPolygon  
https://essd.copernicus.org/articles/17/6647/2025/

Provides estimated heights and building models. Global completeness is not proof of local Dubai accuracy. Use a targeted download if feasible. Inspect actual schema, coordinates, resolution and licence. Some products have CC BY-NC 4.0 restrictions; verify suitability and redistribution before packaging data.

The current official split-release URLs above supersede the older `vitrobot/GBA.LoD1` pointer in the original brief. Actual cached Dubai LoD1 heights showed large disagreements with resolved OSM high-rise heights. Do not replace supplied OSM heights with GBA merely for field completeness. Mixed derived-data redistribution implications remain unresolved; keep local data out of Git pending a licensing decision.

### Dubai Municipality / Dubai Pulse — optional

https://www.dm.gov.ae/open-data2/  
https://www.dubaipulse.gov.ae/

Potential authoritative building information, but unrestricted access to suitable geometry and heights is unverified. Do not make it a blocking dependency or bypass access controls.

### Solar and optional environmental sources

Astral or pvlib computes astronomical solar position without a remote API. Use Asia/Dubai timezone and correct coordinates.

Open-Meteo: https://open-meteo.com/en/docs  
Air quality: https://open-meteo.com/en/docs/air-quality-api

Optional regional forecasts: temperature, humidity, UV, wind speed/direction, dust, PM2.5 and PM10. Check returned variables, units, forecast timestamp, resolution and terms. Do not describe these as street-level readings.

### Height resolution and spatial matching

Prefer credible explicit heights, then matched published height estimates or documented floor-based estimates as justified by actual data. An initial 3.2 m/floor assumption is a screening heuristic, not a universal truth. Preserve uncertainty and source for each building; do not silently invent missing heights.

Match datasets spatially using projected footprint overlap, centroid/location and geometry checks, not IDs alone. Handle ambiguous matches, duplicate buildings, tower/podium parts, conflicting measurements and one-to-many geometries. Do not merge every source blindly. If one dataset is sufficient, avoid needless joins.

Suggested fields: `building_id`, `geometry`, `height_m`, `floor_count`, `height_source`, `height_is_estimated`, `source_dataset`, `data_quality_flag`.

Static data should be acquired, cleaned and cached before serving the application. No repeated OSM/GBA downloads per user request. Store prepared assets locally or as permitted deployment artifacts. Keep large raw downloads out of Git; provide reproducible acquisition instructions and ensure licences allow sharing any included data.

Record dataset version/date, geographic bounds, CRS, height completeness, source provenance and licence. Include buildings outside the walking boundary capable of casting shadows into it, accounting for tall buildings and intended solar elevation range.

## 5. Technical architecture

Implemented stack:
- Frontend: React, Vite, Leaflet 1.9.4 and custom CSS. Next.js, Tailwind, MapLibre and Recharts are not used in the current app.
- Backend: Python 3.12, FastAPI, Uvicorn and Pydantic.
- GIS: OSMnx, GeoPandas, Shapely and pyproj.
- Routing: NetworkX over the prepared directed walking graph.
- Solar: Astral, computed locally without a solar API.
- Storage: cached GeoJSON, GraphML, GeoPackage and local shadow WKB; SQLite is used in preparation, not as application account/database infrastructure.
- Tests: pytest, Node's built-in test runner, real-data evaluation scripts and background browser checks.
- Mapping services: no Google Maps API, Mapbox, external geocoder or live map tiles. Leaflet displays the cached real OSM/GBA-derived features; the Python engine computes routes/exposure. Google Maps was discussed only as a possible manual verification reference.

Use one reusable engine parameterised by area and date/time, not JLT-specific hardcoded logic. Support only validated data coverage in the UI. An additional district should be a new data package, not a rewritten engine.

Suggested structure (adapt to existing repository; do not restructure working code unnecessarily):

```text
ShadeShift/
  CONTEXT.md
  README.md
  .gitignore
  frontend/
  backend/
    data_loader.py
    solar.py
    shadow_engine.py
    exposure.py
    routing_engine.py
    departure_optimizer.py
  data/
    processed/
      <pilot>/
        buildings.geojson
        walking.graphml
        metadata.json
  scripts/
  tests/
  outputs/
  pitch/
```

Expose a small documented interface between frontend and backend for coverage metadata, shadow geometry, route calculation and departure optimisation. Agree on units (metres, seconds, degrees), timestamp format (ISO 8601 with offset) and coordinate order (GeoJSON longitude, latitude). Return actual route geometries, exposure metrics, data-quality flags and explicit errors. Do not hardcode mock API responses in production.

## 6. Intelligence engine requirements

### Solar and shadows

Compute solar elevation and azimuth for requested date/time. Use the opposite direction of solar azimuth for shadows. Simplified vertical extrusion on flat terrain:

`shadow_length_m = height_m / tan(solar_elevation_radians)`

Use an appropriate projected metric CRS, e.g. EPSG:32640 (UTM 40N) for Dubai; never treat degree coordinates as metres. Build swept footprint polygons and union overlapping shadows. Avoid convex-hull overestimation of concave or disjoint geometries. Handle invalid geometry, missing heights, nighttime and very low solar elevations explicitly. Transform output to WGS84 for map display. Model assumptions include flat ground, simplified building geometry, and omissions such as trees and covered walkways unless explicitly incorporated.

### Exposure

Use actual pedestrian edge geometry and intersections with shadow unions. Derive total length, shaded length, estimated direct-sun length and exposure duration using a documented walking speed. Account for unknown information; do not automatically label it as confirmed sunlight or shade. Avoid overlapping-shadow double counting. Inspect elevated/underground paths and exclude or qualify those not modelled correctly.

For time-dependent exposure, estimate the time the walker reaches each segment and evaluate the corresponding shadow state. A static departure-time approximation is an acceptable initial fallback only if labelled honestly and documented.

### Routing

Compute a distance/time baseline on the same legitimate pedestrian graph. Generate diverse alternative paths using distance and exposure-weighted costs. A possible objective is `walking_time + lambda * direct_sun_time`. Explicitly enforce max detour rather than assuming the weighted objective does so. Evaluate feasible candidates and return the best evaluated option; do not claim guaranteed global optimality unless proved.

Use absolute exposure minutes, not just shaded percentage. Return the shortest route if no worthwhile alternative exists. Calculate actual deltas; do not divide by zero when baseline exposure is zero. Snap endpoints only to appropriate nearby accessible graph nodes; reject unreasonable snaps, disconnected paths and out-of-coverage selections.

### Departure optimiser

Evaluate a bounded set of departure times between earliest departure and latest feasible arrival. Include waiting trade-offs; do not blindly recommend hours of waiting. Respect arrival deadline, route duration and max detour. Evaluate the same objective consistently and show the recommended time, estimated arrival, route, and exposure compared with a fair baseline. Allow the user to inspect alternative departures. Do not invent a recommendation when no feasible option exists.

### Performance

For the approximately 6.57 km² pilot, profile before optimising. Cache relevant shadow states (e.g. five-minute slices), use spatial indexing, filter candidate buildings by influence and reuse graph/preprocessing results. Cache keys must include region, date, time and dataset version as applicable. Debounce time-slider requests and discard stale responses. Keep core routing usable without repeated external data downloads. Basemap tiles and forecasts may still need connectivity; prepare a permitted offline/local fallback for the demo.

## 7. Frontend design direction

**The Living City × Architectural Minimalism.** Premium consumer navigation, not a generic SaaS dashboard or Google Maps clone. Use the Stitch design supplied by the owner as a reference if available; do not assume it has been generated or imported.

Palette: warm ivory `#F5F4EC`, off-white `#FCFCF7`, deep forest `#253D30`, shade green `#426B55`, sage `#A8B9A4`, sunlight amber `#E5B66A`, architectural grey `#D5D8CD`, charcoal `#202B25`, secondary text `#68756C`. Use readable contrast, labels and patterns as well as colour. Typography: Geist/Manrope or similar, strong tabular numerals, minimal wordmark `shadeshift.`

One primary map-first screen: approximately 70–75% map, compact journey panel, responsive layout. Mobile can use a bottom sheet if time permits.

- Journey panel: origin/destination, map selection, swap, Leave now / Depart at / Arrive by, date/time, max detour, Find my route.
- Living map: actual geography, building footprints and shadow polygons; amber dashed baseline and solid forest-green recommendation; map legend, zoom and clear coverage boundary. Subtle extrusions optional.
- Sun Dial: draggable timeline, selected time and optional playback. Moving time must trigger genuine calculated results; respect reduced-motion settings.
- Trade-off: emphasize actual extra walking time versus actual estimated sunlight reduction, not dozens of KPIs.
- Journey Fingerprint: time-proportional sun/shade/unknown strip; optional hover highlights actual corresponding path.
- Departure window: exposure-vs-departure chart with recommended point, only where calculated.
- Optional environment panel: regional forecasts, timestamp and general source-based guidance, not medical safety scores.
- Building popup: height and provenance. Data-method explanation and honest model limitations.
- Loading/error states: visible progress, no stale route labelled as current, no routes outside coverage, no fabricated improvements.

Design for clarity, keyboard access, responsive controls, accessible map alternatives and a reliable live demo. Skip fancy animation if the algorithm is unfinished. Never use illustrative design values as measured output.

## 8. Feasibility checks and evaluation

Inspect existing Codex feasibility artifacts first; do not redo costly downloads unnecessarily. Record actual evidence for:
- Valid building footprints; explicit, estimated and unknown heights; count-, footprint-area- and route-relevant coverage.
- Connected pedestrian graph, actual permitted paths and meaningful route alternatives (not nearly identical paths).
- Data source accessibility, licence and local reproducibility.
- Real shadow geometry at multiple times.
- Exposure computation and route/departure constraint compliance.

Screening heuristics (not official/scientific thresholds): >85% usable height coverage and >90% largest-component node connectivity are promising. Check route-relevant buildings and actual sidewalk geometry rather than relying on aggregate figures. If data is inadequate, shrink pilot scope or qualify limitations; do not fabricate accuracy.

### Mandatory tests

| Building height | Solar elevation | Expected shadow length |
|---:|---:|---:|
| 20 m | 45° | 20 m |
| 30 m | 45° | 30 m |
| 20 m | 30° | 34.64 m |
| 20 m | 60° | 11.55 m |

Also test shadow direction, overlaps, concave/multipolygon geometry, CRS, unknown heights, night/low sun, bounded exposure, shortest route fallback, zero baseline exposure, inaccessible endpoints, no path, deadlines, max detour, invalid date/time, and request failures.

Run a realistic set of origin/destination and time scenarios (target 20–30 if feasible). Compare shortest path and recommendation at the same departure time to isolate routing benefit; separately compare time optimisation with stated baseline and constraints. Report actual average/median exposure changes, extra walking duration, success/no-improvement rate, computation latency and data quality. Include poor outcomes and limitations, not only cherry-picked examples.

Where permissible, compare a small sample of heights/geometry or timestamped shadow observations against independent references. Do not equate geometry unit tests with real-world accuracy validation. Sensitivity ranges from estimated heights are scenario estimates, not calibrated confidence intervals. No outdoor testing in extreme heat is necessary.

## 9. Three-person team workflow and ownership

The owner confirms Aabid Anas owns backend/integration and Jay Rana owns frontend. The December 1 two-member confirmation supersedes the earlier proposed third QA/pitch position. No teammates have been contacted or tasks assigned through an external service. Ongoing implementation in this owner's chat should focus on backend/data/integration; coordinate frontend changes with Participant 2.

| Role | Primary ownership | Work to do next | Deliverable |
| --- | --- | --- | --- |
| Participant 1: owner, confirmed backend/integration | `backend/`, `shadeshift_data/`, data preparation/evaluation scripts and Python tests | Resolve reported calculation/API bugs, profile latency, preserve uncertainty, prepare portable local data setup, review evidence for priority structures/heights/access | Stable API/engine, reproducible setup, integrated working version |
| Participant 2: confirmed frontend teammate | `frontend/`, including its source, tests and package lock | Check map picking and popups, mobile layout, keyboard interactions, loading/error states and readability; fix UI bugs using the existing API | Polished map and planner with honest results |
| Person 3: QA/pitch/submission preparation | Planned `team-notes/` and `/pitch/` folders; draft submission material | Independently run complete journeys, record reproducible bugs and actual evidence, prepare pitch PDF/demo script/attribution checklist and registered team details | Test report, pitch PDF and submission-ready drafts |

Paths above are relative to `ShadeShift-Feasibility/` except the competition `/pitch/` requirement, which should be at the eventual repository root. `team-notes/` and `/pitch/` are proposed work locations, not claims that those artifacts already exist. Person 3 reports frontend/backend bugs to the appropriate owner instead of changing both subsystems during parallel work.

### Rules that prevent conflicts

1. Use the owner's identified shared repository, `https://github.com/Aabidanas/ACMW`. Local Git is initialised on `main` with that `origin`; the owner has authorised the initial source commit/push. Prepare a reviewed source snapshot and preserve eligible event history before uploading. The owner explicitly requested renaming the repository to `hah26-LaunchPad` on December 1.
2. Use one branch per workstream, for example `work/backend`, `work/frontend` and `work/qa-pitch`. These are proposed branch names. Person 1 integrates small, tested changes into the agreed shared branch.
3. Own files by subsystem. Ask the current owner before editing their paths or moving shared files. Keep bug fixes and unrelated cosmetic changes in separate reviewable changes.
4. Person 1 owns root `CONTEXT.md`, `AGENTS.md`, main README, shared Python dependencies, API schemas and geographic assets. Teammates send proposed edits or drafts; this prevents simultaneous edits to the same handoff/contract files.
5. Freeze the existing API contract while frontend work proceeds. Discuss field names, units, status semantics or endpoint changes with Person 1 first. Preserve `recommendation=null` and unknown fields.
6. Person 2 owns `frontend/package.json` and `package-lock.json`. Coordinate dependencies that affect deployment/build with Person 1. Each workstream runs its relevant tests before merging.
7. Treat prepared datasets as a shared immutable snapshot. Only Person 1 changes them; record provenance/version and restart the server after a reviewed data update. Do not regenerate geography or rerun large acquisitions independently.
8. Report a bug with steps, date/time in UAE, coordinates/places, constraints, expected/actual behavior, error/request ID and whether it reproduces. Distinguish observed software behavior from field accuracy.
9. Keep main runnable. Integrate frontend/API together when their contract changes, then run the combined checks. Avoid last-minute large refactors and reserve time for the actual demo/submission.

### Immediate work by person

- **Person 1:** review and upload the working source to the linked ACMW repository as authorised; make local data/setup available in a licence-appropriate way; fix backend issues from QA; document uncertainty rather than weakening it for a better demo percentage.
- **Person 2:** finish the currently unverified UI scenarios first: map-point picking, building popups, narrow-screen layout and keyboard place selection. Verify stale-result removal and busy/error handling before adding styling or animation.
- **Person 3:** run the known noon journey, a low-sun case, nighttime, an impossible deadline, a disconnected/mapped-path case and an arbitrary valid OD pair. Draft a five-minute pitch using recorded evidence and explicitly distinguish computational functionality from accuracy validation.

All three should use the same story: a functioning sunlight-planning prototype with transparent uncertainty. No evaluated case currently establishes positive sunlight reduction under separated conditional bounds. Do not advertise the historical nominal percentage as a verified outcome.

### Suggested teammate AI prompts

Frontend: “Read root CONTEXT.md and ShadeShift-Feasibility/docs/MAP_INTERFACE.md. Work only in frontend/. Verify and fix map picking, popups, mobile layout and keyboard interactions using the existing API. Preserve uncertain results and null estimates. Coordinate API changes with the owner. Keep checks in the background and output concise.”

QA/pitch: “Read root CONTEXT.md and current build reports. Independently test the existing app, record reproducible bugs in team-notes/, and draft pitch/demo material in the agreed pitch folder. Do not modify frontend/backend logic or invent benefits. Separate executed checks, unknown accuracy and remaining work.”

## 10. Instructions for Codex / AI coding assistants

- Read this file and inspect existing code, data, feasibility reports and git status before editing. Prefer actual repository state over assumptions in this planning document. Report material conflicts.
- Execute practical tasks when tools permit: create files, run scripts/tests and inspect outputs. Do not stop at generic advice when asked to implement.
- Preserve working functionality; make targeted changes, use existing conventions and dependencies. Explain consequential decisions and blockers.
- Never pretend a download, API, test, integration or deployment succeeded. Mark passed, failed, not run and blocked separately.
- Respect network permissions, licences, rate limits and secrets. Do not bypass controls. Use `.env.example` for configuration and ignore actual secrets.
- Keep mock fixtures explicitly labelled and separate from real data. Never show hardcoded metrics as live results.
- Use honest terminology: predictive geospatial/data intelligence, not fabricated ML claims. No unnecessary LLM.
- Do not claim thermal/medical safety, street-level dust forecasts, verified accessibility or worldwide accuracy. Offer only general sourced environmental guidance if implemented.
- Keep README and data source documentation aligned with the actual implementation. Record limitations and what remains optional.
- At the end of an implementation task, summarise changed files, executed commands/tests, outcomes, unresolved risks and next highest-priority action.
- Do not publish, share repositories, delete user assets or take other external/destructive actions without appropriate authorisation.

## 11. Demo and pitch

Opening: The fastest walking route in Dubai is not always the one with the least direct sunlight. Shadows move throughout the day. ShadeShift makes time another navigational dimension.

Two-minute live demo: choose real endpoints in pilot area, show baseline and recommendation, show actual exposure and duration trade-off, move the Sun Dial and show recalculated shadows/routes, select an arrival deadline and show the best evaluated departure. If a scenario has no benefit, show that honestly. Prepare a tested primary scenario and a fallback, not hardcoded results.

AI/data explanation: building geometry and heights + pedestrian graph + solar prediction → shadow polygons → route exposure → constrained route and departure recommendation. Present measured evaluation, coverage, assumptions and limitations. Emphasise no LLM is needed because the meaningful data component is central.

Impact: start with validated Dubai pilot coverage and expand by preparing additional data packages. Potential future environmental awareness and transit integrations. Do not claim user adoption, health benefits or citywide readiness without evidence.

### Final submission checklist

- [ ] Confirm the three registered team members and accurately state their actual contributions.
- [ ] Repository named `hah26-teamname`, all eligible commits within event window.
- [ ] Real runnable prototype, instructions tested from a clean setup.
- [ ] Actual datasets, acquisition steps, licences and attributions documented.
- [ ] No API keys, secrets or unlicensed data committed.
- [ ] README covers problem, track, architecture, data intelligence and test results, members/roles.
- [ ] `/pitch/` contains final PDF deck.
- [ ] Core demo tested, including failure/fallback scenarios.
- [ ] Repository shared with organisers and submission confirmed before Dec 1, 08:00 UAE time.

## 12. Decision log

- Chosen concept: ShadeShift, Smart Cities / Urban Mobility.
- Confirmed mapped pilot: full OSM Business Bay community 346, 6.5748 km²; executed district coverage and coordinate-routing assets are available locally. No claim of surveyed/verified navigation.
- Core distinction: joint route/departure optimisation with transparent exposure trade-offs, not merely a shaded map.
- Architecture preference: prepared local geographic data, Python GIS engine, map-first React frontend; adapt to working repository.
- Design preference: Living City / architectural minimalism, Sun Dial and Journey Fingerprint.
- Team update: the owner now reports a group of three. Earlier solo-builder assumptions are superseded; section 9 records proposed subsystem ownership without inventing member names. Human team coordination does not authorise autonomous AI-agent delegation.
- Role confirmation: the owner is Participant 1, responsible for backend/integration; a separate teammate is Participant 2, responsible for frontend. Focus this chat's future code work on the owner's backend responsibilities and coordinate shared-contract changes. Participant 3's role remains proposed.
- Owner-authorised frontend change after pulling commit 309e668: map names are clickable buttons and populate From/To automatically, using the last focused field or explicit target; first selection advances to To. Building clicks retain mapped names, blank clicks use selected-point labels, and out-of-boundary checks remain. Labels avoid map overlays so they remain clickable. Removed the routing-options UI while retaining the default screening API mode; backend mapped-path support is unchanged. Replaced promotional website headings with direct planner/map/help copy, preserving uncertainty and source notices. Sixteen frontend tests and the production build passed; background browser checks verified From/To selection, editing From while preserving To, absent routing options and no console errors. This scoped frontend work was explicitly requested by the owner despite the normal team ownership split.
- Backend/data handoff implemented: local `handoff/business-bay-2026-11-30.zip` (5,066,955 bytes) plus SHA-256 sidecar, byte/hash manifest, source notices and 16 warm noon cache files. The ZIP carries seven required assets, the existing review file and notices; raw downloads and dependencies are excluded. `scripts/handoff_data.py` supports pack/verify/non-overwriting install/check. A fresh-copy smoke passed with 957 building features and unchanged uncertainty. Full Python suite: 83 passed. Setup guide: `TEAM_BACKEND_SETUP.md`. No archive was uploaded or sent; `handoff/` remains Git-ignored.
- Priority-gap investigation completed: `DATA_GAP_INVESTIGATION.md`, `scripts/investigate_data_gaps.py` and linked reports rank actual unresolved influence for the noon demo and actual-used sidewalk lengths for eight original noon pairs. Thirteen features affect the shortest route's static sampled uncertainty and eleven the alternative; top sole-contributor targets are Bugatti Residences way 1528707146 and parent/podium ways 723560004 and 1527622190. Construction-date consistency, duplicate conflicts and component geometry need review. Source corroboration for Falcon Tower is 162.7 m versus OSM 163 m, not surveyed shadow validation. Bridge deck datum/shelter and metro-platform access remain unverified. No runtime heights, topology, uncertainty policy or teammate archive changed; no new positive benefit is established. Reproduce the report's static-snapshot accounting checks rather than treating route-metres as sunlight savings.
- Environmental features: explicitly deferred by the owner; build sunlight functionality only.
- Deadline: December 1, 2026, 08:00 UAE time. Prioritise reliable completion over breadth.
- Build authorisation: owner explicitly approved starting development after the audit. Read current build reports rather than treating the original audit-only instruction as an outstanding approval requirement.
- Engine and local API stages complete: executable time-dependent sunlight comparison, bounded departure search and a tested FastAPI interface; preserve unknown/access flags and uncertainty in demos. Map/time-control integration is implemented; next priority is further end-to-end checks and demo preparation while preserving data uncertainty.
- Root `AGENTS.md` directs future coding sessions to read this context before edits.
- Backend first step authorised and implemented: local FastAPI endpoints for coverage/buildings/shadows/routes/departures, strict requests, explicit errors, one-worker shared-cache/busy handling, API docs and reproducible checks. Expanded suite: 73 tests pass; real-data and HTTP smoke checks pass. No frontend, public deployment or new field verification is implied.
- Partial-exposure update authorised and implemented: preserve known route sections, separate structure/height unknowns, compare conditional bounds, retain uncertain candidates without claiming a proven reduction, and prioritise source-backed structure/sidewalk verification. Same 27 real requests replayed; 15 whole-route rejections recovered as partial results; 46 tests pass. Review targets are prepared, but no new deck heights or sidewalk corrections have been verified.

- Map interface stage: implemented in `ShadeShift-Feasibility/frontend/` with React, Leaflet and Vite. Production build, 74 Python tests and six Node tests passed. Real HTTP and background browser evidence is described in `MAP_INTERFACE.md`; unverified UI scenarios remain explicitly listed. No field verification or public deployment is implied.
- Team handoff reconciled November 30, 2026: three people, proposed file ownership/branches, shared API rules, reproducible setup and known limitations recorded in this context. Root `AGENTS.md` is aligned with the new team size. Keep communication compact and browser checks hidden unless requested.
- GitHub: authenticated connector verified as `Aabidanas`; owner identified `Aabidanas/ACMW`, verified accessible and currently public. Local `main` and `origin` were configured. At connection time no code was committed/pushed; the owner subsequently authorised the initial source upload. No teammates were invited and no repository visibility/name was changed.

## 13. Technical handoff: existing files, setup and contracts

### Workspace and current implementation

Owner's workspace: `C:/Users/Other/Desktop/Dev/ShadeShift`. All commands below assume the repository root unless stated otherwise. Use repository-relative paths on teammates' machines; the owner's runtime paths are not portable.

```text
ShadeShift/
  AGENTS.md                         # Coding-session instructions and team boundaries
  CONTEXT.md                        # This master context
  ShadeShift-Feasibility/
    requirements.txt                # Pinned installed Python dependencies
    .gitignore                      # Geographic data, caches, venv and frontend build exclusions
    backend/
      app.py                        # API, errors/CORS, static frontend serving
      models.py                     # Request validation and public field definitions
      service.py                    # Loaded district, shared engine/cache, busy lock, map context
    shadeshift_data/
      routing.py                    # Graph loading, bounded snapping and directed edge splitting
      solar.py                      # Explicit-offset times and local astronomical sun position
      shadow_engine.py              # Ground/verified receiver-plane shadows and cached influence
      exposure.py                   # Time-dependent exposure and ordered fingerprints
      routing_engine.py             # Candidate routes, detour/deadline checks and uncertainty
      departure_optimizer.py        # Bounded departure search and waiting penalty
      structure_review.py           # Evidence-backed structure/access overlay
    frontend/
      package.json / package-lock.json
      vite.config.js                # Development API proxy and production build
      src/App.jsx                   # Journey controls, results, request lifecycle
      src/Map.jsx                   # Geographic layers, markers and building popups
      src/api.js                    # Serial latest-request queue and bounded busy retry
      src/model.js                  # UI result mapping, time/bounds/boundary helpers
      src/style.css                 # Living City visual design and responsive rules
      tests/state.test.js           # Queue, uncertainty and model-helper tests
    tests/                          # Python geometry, routing, exposure and HTTP tests
    scripts/                        # Acquisition, preparation, CLI, evaluation and reports
    data/raw/                       # Local cached source extracts; ignored
    data/processed/district/        # Prepared local serving assets; ignored
    outputs/reports/                # Executed JSON/XML evidence
    outputs/maps/                   # Diagnostic figures, not production response fixtures
    MAP_INTERFACE.md
    BACKEND_API.md
    PARTIAL_EXPOSURE.md
    DISTRICT_DATA_REPORT.md
    BUILD_STAGE_1.md / BUILD_STAGE_2.md
```

The older architecture sketch in section 5 is conceptual. This tree describes the implementation to extend; do not recreate a second backend/frontend based on the earlier sketch.

### Prepared data required on each backend machine

The local handoff is now implemented: `ShadeShift-Feasibility/docs/TEAM_BACKEND_SETUP.md` and `scripts/handoff_data.py` provide `pack`, `verify`, `install` and `check`. A generated archive and SHA-256 sidecar are in the ignored `ShadeShift-Feasibility/handoff/` directory. The archive is prepared locally for the existing team workflow; no data package has been uploaded to GitHub or sent to another person. Original OSM/GBA attribution and unresolved mixed-data redistribution restrictions remain in its `NOTICES.txt`.

`ShadeShift-Feasibility/data/processed/district/` contains `dataset.json`, `boundary.geojson`, `buildings.gpkg`, `walking_inside.graphml`, `walking_mapped_paths.graphml`, `water.geojson` and `pois.geojson`. These are required by the current server. Optional existing assets include `walking_halo.graphml`, diagnostic GeoJSON, `structure_review.json` and `shadow_cache/`. Preserve review evidence and overrides. Building GeoJSON is also available but the serving engine reads the GeoPackage.

A source-code clone alone will not contain ignored geographic assets. Arrange a licence-appropriate local data handoff with the owner or follow the existing acquisition/preparation reports. Do not repeatedly download the approximately 648 MB GBA source files or regenerate the district merely to start a teammate's session. The server fails if required assets are absent; it does not acquire them automatically. No unrestricted public data redistribution has been established.

The default graph has 1,645 nodes/4,280 directed edges; map context deduplicates physical line geometries to 2,140 features. The map context also contains 34 water features and 139 mapped source POIs. Core building features have 383 explicit OSM heights, 121 floor estimates, 388 GBA estimates and 65 unresolved heights. Features include parents/parts; these are not counts of unique occupied buildings.

### Local setup and run

The owner already has a working `.venv`. For another machine, install Python 3.12 and a Node version compatible with the locked Vite build (the owner used Node 24). Create the environment once from `ShadeShift-Feasibility/`:

```powershell
py -3.12 -m venv .venv
& '.\.venv\Scripts\python.exe' -m pip install -r requirements.txt
```

Use an available Python 3.12 interpreter in place of `py -3.12` if needed. Do not copy the owner's virtual environment to another machine. Install the prepared data before starting the API.

Build the frontend from `ShadeShift-Feasibility/frontend/`:

```powershell
npm ci
npm run build
```

Then start from `ShadeShift-Feasibility/`:

```powershell
& '.\.venv\Scripts\python.exe' -m uvicorn backend.app:app --host 127.0.0.1 --port 8000 --workers 1
```

Build before starting the server: `/assets` is mounted when the built assets exist at startup. The app is at `http://127.0.0.1:8000/`, API docs at `/docs`, and health at `/health`. Temporary QA servers were stopped after checking; do not assume a process remains running. Restart after data or review-overlay changes.

Development alternative: run the backend above, then `npm run dev` from `frontend/` in another terminal. Vite proxies `/api` to port 8000. Its printed local URL is the dev app. A teammate's `127.0.0.1` refers to their own computer, not the owner's server. Do not expose the API publicly or alter network access as a side effect of the handoff.

Configuration: `SHADESHIFT_DATA_DIR` selects an already prepared compatible package. `SHADESHIFT_CORS_ORIGINS` is a comma-separated list; defaults allow localhost/127.0.0.1 frontend origins on ports 5173 and 3000. No map API key is required. The runtime API version is currently `0.1.0`.

### API contract to preserve

| Method/path | Request | Result |
| --- | --- | --- |
| `GET /health` | None | Ready status and dataset identity |
| `GET /api/coverage` | None | Boundary, units/timezone, model limits, dataset summary/provenance |
| `GET /api/map-context` | None | Cached road/water/place FeatureCollections |
| `GET /api/buildings` | Optional `bbox=west,south,east,north` | Intersecting whole building features with original attributes |
| `GET /api/shadows` | `timestamp`, optional `height_scenario`, `bbox` | Shade and separate unknown-influence FeatureCollection |
| `POST /api/routes/compare` | See example below | Ordinary shortest baseline and evaluated alternatives |
| `POST /api/departures/optimise` | See example below | Bounded departure comparison/plan |

Success envelope: `{ "request_id": "...", "dataset_id": "...", "result": {...} }`, except health. Error envelope: `{ "request_id": "...", "error": { "code": "...", "message": "...", "details": ... } }`. Distances use metres, durations seconds, angles degrees and GeoJSON/coordinate arrays longitude then latitude (WGS84). Use explicit-offset ISO timestamps; the engine normalises to Asia/Dubai. Encode `+` as `%2B` in query-string timestamps or use `URLSearchParams`.

```json
{
  "origin": [55.2614374, 25.1910917],
  "destination": [55.2668184, 25.1927499],
  "departure": "2026-11-30T12:00:00+04:00",
  "max_detour_seconds": 120,
  "mode": "screening",
  "height_scenario": "central"
}
```

Route comparison optionally accepts `arrival_deadline`. `mode` is `screening` or `mapped_paths`; the latter is fragmented and may reject ordinary journeys. Height scenarios are `central`, `lower`, `upper` sensitivity heuristics. API maximum detour is 0–1,800 seconds; default 120. Normal snapping is at most 35 m. Paths per strategy are currently bounded internally at three for API requests; do not expose an unbounded search.

```json
{
  "origin": [55.2614374, 25.1910917],
  "destination": [55.2668184, 25.1927499],
  "earliest_departure": "2026-11-30T11:50:00+04:00",
  "arrival_deadline": "2026-11-30T12:20:00+04:00",
  "max_detour_seconds": 120,
  "max_wait_seconds": 600,
  "step_seconds": 300,
  "waiting_penalty": 0.25,
  "mode": "screening"
}
```

Departure search optionally accepts `latest_departure`. API wait range is 0–7,200 seconds; integer step is 60–900 seconds; at most 25 departures; waiting penalty is finite in 0–10. Departure search uses the central height scenario. The current UI uses a same-date deadline and offers a smaller set of wait/detour choices; an earlier deadline does not silently become tomorrow.

Invalid fields, naive times and unsupported coordinates/time return 422. Useful domain codes include `unsupported_low_sun`, `out_of_coverage`, `endpoint_on_water`, `no_nearby_path`, `same_access_point`, `no_path`, `invalid_deadline` and `too_many_departures`. Feasible computations that find no improvement or cannot meet a schedule return explicit result statuses with HTTP 200. Busy calculations return 503 `engine_busy` with `Retry-After: 2`. Unexpected errors return 500 with request ID and local server log evidence.

One worker and the process-local lock protect shared state. Do not increase workers to bypass the lock without redesigning concurrency/cache handling. The frontend serialises heavy requests, coalesces superseded work, prioritises journeys, ignores stale results and retries busy errors a bounded number of times. An aborted HTTP request does not guarantee cancellation of a CPU calculation.

### Exposure fields and display rules

| Field/status | Meaning and handling |
| --- | --- |
| `walking_time_s`, `distance_m`, `arrival` | Actual computed route duration/distance/arrival under stated walking speed; not verified travel times |
| `modelled_shade_time_s` | Predicted shade from eligible building geometry/heights |
| `sun_outside_unknown_envelope_s` | Modelled sunlight outside unresolved-building influence |
| `height_unknown_time_s` | Time affected by unresolved-building influence |
| `unmodelled_path_time_s` | Time on unmodelled structures/covered/indoor paths |
| `unknown_time_s` | Total unknown duration; do not double count it |
| `modelled_sun_time_s` | Full-route unshaded proxy only when structurally applicable; otherwise null |
| `partial_modelled_unshaded_time_s` | Applicable sections only; not a full-route estimate |
| `sun_time_bounds_s` | Conditional lower/upper bounds; not confidence intervals or field guarantees |
| `fingerprint` | Ordered sun/shade/unknown/night segments; unknown reason differentiates structure and building influence |
| `trade_off_uncertain` | Bounds overlap; `recommendation=null`, inspect `candidate_for_review` |
| `partial_exposure` | Shortest fallback with structural unknowns retained |
| `no_improvement` | Keep shortest under evaluated candidates/model, not proof of no better real-world route |
| `improvement_found` | Baseline lower minus candidate upper exceeds one second under stated assumptions |
| `departure_trade_off_uncertain` | Uncertain departure plan in `candidate_for_review`; no recommendation |

Unknown is never zero sunlight by default. Known-height errors, sidewalk position, trees and omitted shelter/3D geometry are not fully bounded. For a departure plan use its `same_departure_baseline` to compare routes, and keep the earliest-shortest baseline separate. Never turn a conditional range into a precise “minutes saved” claim.

### Reproduce checks without repeating acquisitions

From `ShadeShift-Feasibility/`:

```powershell
& '.\.venv\Scripts\python.exe' -m pytest tests -q --junitxml=outputs/reports/map_api_tests.xml
& '.\.venv\Scripts\python.exe' scripts/check_api.py
```

From `frontend/`:

```powershell
npm test
npm run build
```

With the built API/map server running, from `ShadeShift-Feasibility/`:

```powershell
& '.\.venv\Scripts\python.exe' scripts/check_map_assets.py
```

`scripts/evaluate_partial_exposure.py` replays the same 27 real cases; it took about 351 seconds with cached shadows. Run only when a material engine/data change justifies that cost. Do not overwrite historical reports to imply previous unavailable or uncertain cases were field-verified. Unit tests use explicitly synthetic fixtures; real geographic checks are reported separately.

Latest recorded evidence: `outputs/reports/map_api_tests.xml` (74 tests, zero failures/errors), `map_http_check.json`, `api_smoke_check.json`, `partial_exposure_evaluation.json`, `partial_exposure_scenarios.json` and current map/API docs. Six Node tests and the production build also passed. Python HTTP tests emitted a non-failing test-client adapter deprecation warning. This context update does not rerun the expensive route batch or claim new validation.

### Known gaps and first QA priorities

- Actual deck-height overrides and verified sidewalk corrections remain zero. Review seven source-way targets and 12 sidewalk corridors using the existing queues; three bridge way IDs may represent fewer physical crossings.
- Separate pedestrian geometry is disconnected. About 79.3% of default graph edges are road-based geometry; sidewalk positions and public access remain unverified.
- Approximately 93.2% resolved core height fields do not imply height accuracy. GBA disagreement on high rises remains material, and broad unknown influence prevents confident benefits in the current replay.
- Mobile breakpoints, map-point picking, building popups and keyboard place selection need dedicated end-to-end checks. They are implemented but not all were covered by the completed browser scenarios.
- Previously completed browser scenarios: real noon uncertain route comparison, slider changes/stale clearing, low-sun error, night fallback, native time entry and arrival planning with three departures. No console errors were observed in those checks. No new visual preview is requested.
- Performance figures are local observations, not guarantees: the earlier warm real API route took roughly 7.6 s and a departure search 14.8 s. Cold shadow generation can add latency.
- There is no completed public app deployment, final pitch PDF or submission confirmation. Source upload is now authorised; verify its current remote commit separately. Do not equate a connected GitHub account/remote with uploaded source or an eligible submission.

### GitHub connection and remaining repository work

- Account verified through the GitHub connector: `Aabidanas`. Repository: `https://github.com/Aabidanas/ACMW` (public when inspected), selected by the owner.
- Local repository root: `C:/Users/Other/Desktop/Dev/ShadeShift`, branch `main`, remote `origin` = `https://github.com/Aabidanas/ACMW.git`.
- Initial remote configuration needed elevated filesystem access. Git reported sandbox-created metadata under a different local Windows account; the successful configuration used a command-scoped `safe.directory` exception for this exact workspace. No global Git trust setting was changed. If the owner's terminal reports dubious ownership, resolve that local ownership/trust issue explicitly for this workspace; do not disable Git's check globally.
- The owner explicitly requested pushing all project files. Upload the reviewed source, documentation and retained reports while respecting existing geographic-data/dependency/cache/secret exclusions. Do not force-add ignored datasets. Check the local/remote commit to establish upload success; a connector connection alone is insufficient.
- Keep geographic sources, prepared data, shadow caches, virtual environments, `node_modules`, generated frontend builds and secrets out of source commits according to the existing ignore files. Coordinate how teammates obtain required local data separately.
- No invitations, issues, PRs, public deployment or organiser submission were sent. Team member GitHub handles and exact roles remain to be supplied.

- Source upload authorised November 30, 2026: user requested pushing all files to ACMW. File review found 177 eligible files (about 14.6 MB) before adding the root README, no credential-pattern matches and no pre-existing remote refs. Required local geographic assets remain ignored and are not included in the source upload.

- Successful source push recorded November 30, 2026: initial commit 80f55a7 (Build ShadeShift Business Bay sunlight planning prototype) uploaded 178 project files to Aabidanas/ACMW main. Git reported a successful new main branch and configured origin/main tracking. Source, documentation, tests and retained reports/maps are included; ignored raw/prepared geographic datasets, caches, .venv, node_modules and generated frontend builds remain local. Account connection, repository upload and public app deployment are separate; only the first two are completed.
