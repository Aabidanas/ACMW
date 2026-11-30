# ShadeShift architectural frontend redesign

Implemented locally on November 30, 2026 using the [Impeccable skill](C:/Users/Other/.codex/plugins/cache/openai-curated-remote/impeccable/4.3.1/skills/impeccable/SKILL.md), following the owner's architectural reference. The owner confirmed direct implementation and sunlight-only scope.

## What changed

- `/` is now a warm ivory/olive homepage with an editorial headline, restrained navigation, architectural district model, actual sample comparison, solar information, time scrubber and exposure fingerprint. Weather, wind, dust and air quality remain deferred.
- The architectural canvas uses real Business Bay footprints and supplied building heights. Unknown heights stay flat; stored data is unchanged. Shadow polygons and sample paths come from the existing API. This presentation does not replace the real navigation map.
- `/#explore` retains the real Leaflet journey planner, searchable/clickable locations, map picks, date/time, current-location control, detour budget, shortest/alternative comparison, arrival planning, exposure stretches and ten-minute comparison. Data and licence notices remain visible.
- Actual sample durations and sunlight ranges are computed. Loading, unavailable, no-improvement and uncertainty headings are distinct. No benefit is copied from the reference image. Unmodelled sections, assumed sunlight and unverified access remain explicit.
- The map mounts only when visible, refits route bounds around overlays after resizing, and its noninteractive canvas layers no longer intercept named-location clicks.
- Self-hosted Manrope, shared SVG icons, warm design tokens, visible keyboard focus and reduced-motion styles carry the identity through both surfaces.

## Files and handoff

New components: `frontend/src/Home.jsx`, `ArchitecturalModel.jsx`, `Icons.jsx`. Visual overrides: `frontend/src/design.css`; imported after retained functional styles in `main.jsx`. Integration and map fixes: `App.jsx`, `Map.jsx`. Font and licence: `frontend/src/assets/fonts/`.

Root `PRODUCT.md`, `DESIGN.md`, `.impeccable/design.json` and the surface brief record the product decisions and finished design system. Geographic data, backend contracts and routing calculations were preserved. Earlier access-routing edits in this working tree remain separate from this redesign.

## Executed checks

- 89 Python tests passed (`outputs/reports/redesign_tests.xml`); one existing non-failing Starlette/httpx deprecation warning.
- 17 frontend Node tests passed; Vite production build passed.
- `scripts/check_map_assets.py` passed against the running local server: HTML, built assets and real geographic context.
- Browser QA at1440×900 and390×844: homepage/explorer composition, responsive framing, no observed horizontal overflow, sample handoff, actual route comparison, longest stretch, same-shortest ten-minute comparison, arrival deadline planning, search, clickable building label and explanation dialog.
- Real noon sample: shortest13.5 min, evaluated alternative13.9 min; overlapping sunlight bounds retain no recommendation. A12:30 arrival deadline with12:00 earliest and zero wait produced an evaluated12:00 departure arriving12:13, with uncertainty retained.
- Homepage scrubber12:00→12:15 cleared stale results and recalculated solar state and exposure. The displayed date is explicitly30 November2026.
- Clicking the named Metropolis label filled `To` with `The Metropolis`, preserving `From` as `Opal Tower`.
- Mechanical Impeccable detector ran once and returned no findings. Independent finish review found four issues; status copy, evidence text sizing, skip-link presentation and responsive route framing were corrected and scored resolved. Final disposition: ship at the reviewed scope.
- No browser console errors observed in the final tested session. Captures are retained in `.impeccable/review/`; they are QA artifacts, not website assets.

## Run

From `frontend/`: `npm run dev` for Vite with the API proxy, or `npm run build` to update the app served at `http://localhost:8000/` by the existing single-worker FastAPI server. See `MAP_INTERFACE.md` for backend startup.

## Limits

The canvas is a simplified architectural presentation, not a surveyed 3D model. The home timeline is a06:00–18:00 inspection range, not calculated sunrise/sunset; unsupported low-sun times remain unavailable. Source geometry, heights, sidewalk alignment and entrance access retain their existing uncertainty. No weather feature, field validation, public deployment or GitHub push was added. The current-location control was preserved but a new GPS permission/field test was not performed. Browser QA covers representative cases and two viewport sizes, not every route, place or device.
