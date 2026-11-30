# ShadeShift — working map interface

The React/Leaflet interface is connected to the real local API. It uses the existing Business Bay data and does not download map tiles, call a geocoder or substitute saved example responses. Frontend source is in `frontend/`; the backend serves its production build at `/`.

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
- Detour, mapped-path-only mode, district fit, map zoom, origin/destination swap, unknown-influence toggle and an explanation dialog are included. The layout has a side panel on desktop and stacked map/planner on narrow screens. Semantic controls, keyboard place buttons, labels, focus outlines and reduced-motion handling are present.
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
