# ShadeShift — working map interface

The React/Leaflet interface is connected to the real local API. It uses the existing Business Bay data and does not download map tiles, call a geocoder or substitute saved example responses. Frontend source is in `frontend/`; the backend serves its production build at `/`.

Latest UI update: map labels are clickable and fill From/To with the mapped name. The first selection sets From, then selections set To; focus either field or use its target button to choose which endpoint to change. Clicking a building also preserves its name. Labels underneath map panels/controls are omitted to prevent blocked clicks. The routing-options section is removed; requests use the existing screening network. Planner, map and help headings use direct wording while retaining data limits and attribution. Sixteen frontend tests, the production build and background browser selection checks passed for this update.

## Run

From `frontend/`, install the locked dependencies with `npm ci`, then `npm run build`. From `ShadeShift-Feasibility/`, start:

```powershell
& '.\.venv\Scripts\python.exe' -m uvicorn backend.app:app --host 127.0.0.1 --port 8000 --workers 1
```

Build before starting the server so the asset mount is registered. The map is then at the server root. For development, start the API and run `npm run dev` in `frontend/`; Vite proxies `/api` to the local API. No public deployment was made. Generated `frontend/dist/` and dependencies are ignored; source and `package-lock.json` reproduce the build.

## Implemented behavior

- The full 6.57 km² district boundary, 957 building features, 2,140 deduplicated graph geometries, 34 water features and 139 source places support the map. These counts are source features, not independently verified streets or entrances. `/api/map-context` supplies cached water/road/place context with attribution.
- Origin and destination can be chosen through mapped-place search or target buttons followed by a map click. The default request uses the existing bus-stop/Choithrams access-point coordinates; it is editable, and no benefit or route is hardcoded. Backend snapping, water checks and access flags still apply. No fictitious last-metre connectors are drawn.
- The date, offset-aware UAE departure time and Sun Dial trigger actual shadow requests. A five-minute representative timestamp is shown separately from the selected time. Predicted shade, buildings and optional unknown-height influence use separate layers. Building popups retain actual height/source information and unknowns.
- Find my route calculates a real shortest baseline and evaluated alternative, with actual walking times, conditional sunlight bounds and ordered fingerprints. After a first calculation, changes to endpoints, time, detour or routing mode trigger a debounced fresh calculation and clear prior results. Unknowns remain visible; overlapping bounds are labelled uncertain and not promoted to a recommendation.
- Arrive by exposes earliest departure, same-date arrival deadline and maximum wait. It displays the actual departure plan, waiting/arrival times, same-departure route comparison and evaluated departure options. Selecting a departure requests its fixed-time route comparison. It does not silently roll an earlier deadline into the next day.
- Detour, district fit, map zoom, origin/destination swap and an explanation dialog are included. The API still supports mapped-path-only requests, but that setting is no longer exposed in the planner. The layout has a side panel on desktop and stacked map/planner on narrow screens. Semantic controls, keyboard place buttons, labels, focus outlines and reduced-motion handling are present.
- A serial request coordinator coalesces pending shadow requests, prioritises journeys and ignores stale successes/errors. It does not rely on aborting a fetch to stop Python work. Busy retries are bounded; unsupported times and routing errors remain explicit. No old shadows or route results remain labelled current after an input change.

## Executed checks

The production Vite build passed. **74 Python tests** passed, including API contracts and map-context availability while the engine is busy. **Six Node tests** passed: stale response suppression, latest-only queueing/journey priority, invalidated errors, bounded busy retries, uncertain/departure result mapping, explicit Dubai timestamps and boundary holes.

Real HTTP checks verified the server's HTML and map context using cached data. Background browser checks verified:

- Real noon shadows and a route comparison: shortest 13.5 minutes, evaluated alternative 13.9 minutes, with overlapping conditional sun ranges and a visible **Trade-off uncertain** label.
- The Sun Dial clears earlier results and requests new calculations. Low-sun input clears the old journey and shows unsupported shadow state. Nighttime returns **Keep the shortest route** with a separate night state.
- Native time entry updates calculations after input handling was improved; it is not just a changed displayed input value.
- Arrive by at noon, deadline 12:30 and maximum wait 10 minutes returns the real uncertain plan and three evaluated departures (12:00, 12:05, 12:10), without inventing a waiting benefit.
- No browser console errors were recorded during these completed checks.

Browser checks were kept in the background after the owner's instruction, and their temporary tabs were closed. No screenshots or preview are required to run the app. Mobile breakpoints are implemented but have not been separately browser-verified; map-point picking and building popup behavior remain implementation-level checks rather than completed end-to-end browser scenarios.

## Remaining limits

The interface adds usability, not field validation. Exact bridge elevations, sidewalk alignments, access and height accuracy remain unresolved as documented in `PARTIAL_EXPOSURE.md`. Unknown influence is not shade. Conditional bounds assume mapped geometry and known-building attributes; they are not confidence intervals or a field guarantee. The prototype is sunlight-only and makes no medical safety or turn-by-turn navigation claim. Existing cold-computation latency remains; loading and busy handling are visible. Place search covers the cached source POIs, not every address. No authentication, public hosting, live tile service, wind, weather or sandstorm feature was added.

November 30 access fix: mapped access search now uses 100 m, with nearby connected candidates and explicit larger-gap warnings. Suggestions beyond that radius require a click to select the mapped point. GPS accuracy remains 35 m. Route/departure gaps are excluded from walking time and exposure; no entrance connector is invented. Details and real-data evidence: `ACCESS_ROUTING_FIX.md`. Production build and 17 Node tests passed; live noon API recovered Trillionaire Residences to Opal Tower. This access change was checked through tests/build/live HTTP; no new browser interaction check is claimed.

## Architectural frontend redesign — November 30

The built root `/` now shows the architectural homepage; `/#explore` opens the existing real map/planner. Header and hero buttons switch surfaces without replacing backend routing. The home canvas uses actual cached footprints and supplied heights, leaving unknown heights flat; it is a presentation, while Leaflet remains the navigation map. The dated calculated sample uses real API comparisons and explicitly preserves uncertainty. No weather feature was added.

`frontend/src/design.css` layers the new tokens/layout over retained functional styles. Self-hosted Manrope is bundled as an asset; its source and OFL are in `frontend/src/assets/fonts/`. No external font request is needed at runtime. `PRODUCT.md`, `DESIGN.md` and `.impeccable/design.json` carry the product/design handoff.

Named map labels remain clickable and now reliably retain their names after route rendering; noninteractive full-map canvases do not intercept them. Route bounds refit when map dimensions change, taking top/bottom controls into account. The map mounts only while the explorer is visible.

Executed verification and remaining limitations: `FRONTEND_REDESIGN.md`, `outputs/reports/frontend_redesign_check.json`, `outputs/reports/redesign_tests.xml`. Homepage and explorer were checked at1440×900 and390×844. No all-device, GPS field or real-world walkability claim is made.

## Blended explorer panels — November 30

`/#explore` now uses a full-width real Leaflet map behind warm translucent planner, right-side comparison and bottom time scrubber, following the owner's second reference without palm imagery. `frontend/src/explorer.css` layers these scoped styles after the existing design. Newsreader is self-hosted for explorer headings/action/verdict; controls retain Manrope. The homepage is unchanged.

Comparison rows use actual walking time and sunlight ranges. The prominent verdict distinguishes uncertainty, no improvement, improvement and infeasible arrival/departure. Detailed fingerprints, stretches, departure inspection and ten-minute comparison remain under **Exposure & route details**. Current-location/example actions and selection guidance remain under **Location tools & map selection**. Access gaps and arrival constraints stay visible outside the details.

Desktop planner/result overlays are excluded from route-fit padding and label placement. Mobile stacks panels and fits the full route in the map. Tests:17 frontend Node tests and production build passed. Browser checks at1440×900 and390×844 verified both endpoints/full route, no horizontal overflow, expanded exposure tools, longest-stretch toggle, real ten-minute comparison and a12:01 infeasible deadline. No browser console errors observed; finish review approved all three corrected findings. Report: `outputs/reports/blended_explorer_check.json`. Prior backend tests remain prior evidence; no backend changes or new field validation were performed.

## Calculated percentages and readable flow

Explorer rows show each route’s estimated sunlight fraction (`estimated_sun_seconds / walking_seconds`). The headline compares absolute estimated sunlight durations: `(shortest_sun - alternative_sun) / shortest_sun ×100`, using full-precision API durations. It does not compare the two route fractions. Negative changes are increases. Structural unmodelled exposure, missing values and zero baseline suppress reduction percentages; no-feasible states remain explicit.

The estimate includes the documented assumed-sun treatment of unknown building heights. Immediate caveats and the **Why this percentage?** disclosure keep this distinct from a model-conditioned bound or observed shade gain. The disclosure separates modelled sunlight, assumed sunlight, total estimate, formula and conditional ranges. The real noon example is50.9%less estimated sunlight (≈51%), while known-model sun is0.6→0.7min and assumed sun7.7→3.4min; the point estimate does not establish a clear shade benefit.

Desktop planner/outcome use natural grid/page flow, removing internal scrollbars. Expanded cards reserve space above the dial. At≤1000px the map and panels stack; short screens may require normal page scrolling. Typography is14px for the explanation and13–16px for comparison labels/durations. Main controls remain reachable; no nested planner scrolling was observed at1440×900, including arrival planning.

Executed:19Node tests (including percentage denominators/negative changes/zero/missing/structural unknowns), production build, real sample and arrival browser checks at1440×900,900×900 and390×844. No horizontal overflow or console errors observed. Final finish review passed after correcting an expanded-card/dial overlap. No backend/data changes or new field validation.

## December 1 compact map controls

Owner explicitly requested removing the percentage explanation and result content beneath the route comparison, including data limits. The map-time slider now sits directly above the results at the same width; it remains available before a route is selected. The colour legend occupies one line at the map bottom, with horizontal legend scrolling on narrow screens. Zoom/fit controls are offset from the right panel on desktop.

Exposure & route details retains only shortest/alternative comparison and Show stretch. The former paragraph explanations, result fingerprints, ten-minute-comparison control, data-limits disclosure and departure-list UI are removed. The backend/API still provides these calculations/metadata. Percentage estimates, brief uncertainty indication, unverified-access gaps and arrival state remain. About/source attribution is preserved.

Executed checks:19frontend tests,production build,real sample,comparison expansion,Show/Hide stretch,desktop/mobile same-width slider/results,one-line legend,no mobile horizontal page overflow and no console errors observed. No backend changes or new routing/field-validation claims.

December1 update: owner removed the entire remaining Exposure & route details section, including stretch controls. Desktop workspace is constrained to viewport height, with shorter-screen spacing. Tested1440×900 and1280×720: document height equals viewport height; legend and submit stay visible, including arrival inputs at720. Mobile keeps its stacked layout. This supersedes prior result-detail/Show stretch UI descriptions.

December1 owner-directed removal: removed Walking access point distance labels from origin/destination fields and the planner prototype/unverified footer. Removed homepage Journey Fingerprint and Sun & shadows panels from the second screenshot. Time scrubber, real map/route calculation, attribution, About information and route-specific uncertainty/error states remain.19Node tests and production build passed; browser confirmed all four removed UI elements absent after a real sample calculation, with no console errors.

December1 practical trade-off rule: owner requested replacing the generic no-recommendation UI message with a simple algorithm. `assessWalkingTradeoff` evaluates the displayed shortest/alternative pair: worthwhile requires≥60s and≥15%less estimatedsun, and savedsun seconds≥extra walking seconds. These are initial product-preference thresholds, not scientifically validated comfort/safety thresholds. Full-route missing/structuralunknown exposure returns insufficient-data; zero baseline keeps shortest; infeasible/deadline/detour states remain blocked. Decision confidence is separate: if more than half of either estimate comes from unknown-height assumedsun, show lowconfidence. API's model-conditioned status/null recommendations remain unchanged; this frontend heuristic compares routes at the same departure, not the whole waiting-time/departure objective. Real noon sample shows Worth the extra walk · estimated,4.3minless estimatedsun for0.5minextra walking, lowconfidence.21frontend tests and production build passed; real browser sample/720px layout passed after transient busy-engine reload. No backend/data changes.

December1 single-message decisions: owner requested only one concise result message and no explanation paragraphs. Results retain numeric route comparison and one verdict; removed duplicate badge, confidence/reason paragraphs and access/arrival prose from this panel. Matching LineString coordinates within1e-7degrees yield Same route—keep the shortest after feasibility checks. Distinct routes with sunlight and walking differences both under3seconds yield No difference—keep the shortest; rounded equality alone is not used to claim identical geometry. Other worth/shortest/incomplete/infeasible decisions remain. Confidence and backend uncertainty are retained in data/compact hover information, not paragraphs.22Node tests and production build passed. Exact screenshot journey Executive Tower M→Muhammad Iqbal Restaurant,2026-12-01T14:41+04:00,10mindetour reproduced11.3min/55%sun onbothroutes; initial livecheck had no extra paragraphs or console errors.

December1 percentage/status correction: owner clarified that the percentage summary must remain, while practical statuses should be small amber sans-serif text. Restored compact olive summary with sun icon and actual extra walking/estimated percentage change (sample+0.5min for≈51%less estimateddirectsunlight). All decisions—including Not enough data to judge—now use12px Manrope amber text without a large serif status box. Same/no-difference/infeasible/missing-data cases do not fabricate a percentage summary. No explanation paragraphs restored.22Node tests and production build passed; real sample browser confirmed percentage,12pxamberstatus,no page overflow at720px and no console errors.

December1 route hover: shortest/alternative result rows now subtly highlight their respective mapped geometry on pointer hover or keyboard focus. Highlight uses a pointer-transparent SVG emphasis layer at9px, retaining amber dash/forest identity; clearing hover/focus restores the map. No rerouting/API calculation or map refit is triggered, and emphasis is tied to its result view to avoid stale routes.22Node tests and production build passed; browser keyboard focus verified amber/green9px paths and zero emphasis paths after blur, with no console errors.


## Optional walk simulation (December 1)

`Animate walk` appears under a valid route result when geometry and exposure fingerprint agree. It uses the existing practical route verdict and a theme-green rounded person icon. Controls support play/pause, reset, scrubbing,20x/40x/80x speed and close. The journey clock and current predicted sunlight/shade/night/unknown state follow the timed route fingerprint. Estimated sunlight includes a separately displayed assumed contribution from unresolved heights; structural unknown sections remain outside that estimate and make it partial. This is simulated exposure, not live observations. The map-time slider and background shadow layer remain at their existing preview time.

Playback never requests a route/shadow per frame or recentres the map. It removes stale markers on changed routes/close and pauses for hidden tabs or leaving the explorer. Reduced-motion preference provides manual30second steps. The figure is an original generated asset inspired by the owner-supplied style, not a copy of the watermarked stock image.27Node tests and production build passed. Real sample playback ends at245.8579529348seconds estimated sunlight, exactly matching the calculated alternative; desktop1280x720 and mobile390x844 checks passed.

Playback refinement: fractional projected pixels remove whole-pixel stepping. The gentler gait pauses in place. The person turns amber for modelled sunlight, olive for modelled shade and charcoal for unknown/night, following the same timed fingerprint as the status text. Reduced-motion mode removes gait/colour transitions. Browser verified all three real daylight states and fractional positioning.

Night styling follows the actual displayed shadow state. Night uses a slate map, dark water, muted buildings, brighter route strokes and a moon icon; the cream controls and explicit night message remain. Style changes recolour existing layers without refitting or changing route calculations. A fixed button offset was removed so the detour slider has16-18px clearance above Find my route.27frontend tests/build and day/night,720px desktop arrival-layout and390px mobile browser checks passed.

Navigation and the enabled Find my route action also provide230ms warm glass-like hover/focus feedback. Fine-pointer hover adds a1px route-button lift. Disabled actions stay still and reduced-motion settings remove transitions. These are visual changes only; API contracts and calculations remain unchanged.

Header navigation now contains only Home and Explore Routes. Both directions were browser-checked after removing the How It Works and Urban Impact header entries; production build passed.

Final header correction: the logo returns home. The explorer has no redundant Home/Explore Routes controls; Explore Routes remains on the homepage. Coverage uses an opaque warm-white background with dark olive text for day/night contrast. Build and both navigation directions were browser-checked.

Partial exposure display: incomplete routes show whole-walk sunlight percentage ranges calculated from the existing conditional sunlight bounds. Percentages round outward and retain unknown exposure in the interval. A single improvement percentage remains suppressed when sections are unmodelled. The compact verdict says Shade benefit unclear—keep the shortest. Missing/invalid bounds show Exposure unavailable.29frontend tests and build passed, plus a retained real partial-route check.

Time availability notices: a dismissible popup explains nighttime versus unsupported low-sun daylight in plain language. Night still permits shortest-walk calculation. Unsupported walking samples explain changing departure time. Change map time opens/focuses the existing slider; it does not change user input automatically. Daylight removes the notice and duplicate map warnings stay suppressed.30frontend tests and build passed. Website tagline is now Beyond the shortest route.

Optional explorer header badge: today's daily maximum UV forecast and current sky label for Business Bay, sourced from Open-Meteo with attribution. It remains tied to the actual Dubai date even when the map previews another day. The frontend polls the cached endpoint once per minute and on returning to the tab; failed retrieval shows Conditions unavailable/UV dash. It does not block routing.99Python tests,30frontend tests and build passed; real forecast/endpoint and390px mobile header checks passed.

Desktop normal-zoom refinement: compact68px header and310px/342px side panels reproduce the owner's90%-zoom reference proportions at100%. Checked1365x623: no page overflow, arrival submit remains above the legend, and expanded walk controls fit. Homepage/mobile and calculation behavior remain unchanged. Build and background browser checks passed.
