# ShadeShift working instructions

Read `CONTEXT.md` before architectural decisions, code, UI or competition deliverables. Inspect actual code/data and current reports before claiming a feature or result works. Keep the context decision log aligned with material implementation changes.

Current owner decisions:
- Build the full mapped Business Bay pilot (OSM community 346, approximately 6.57 km²), with honest unsupported-area/time handling.
- Current features are sunlight, building shadows and pedestrian route/departure optimisation only. Weather, wind, dust and sandstorms are deferred.
- The owner has a group of three and confirmed they are Participant 1, owning backend/integration. Participant 2 is another teammate owning frontend. Participant 3's QA/pitch role remains proposed. Follow `CONTEXT.md` ownership boundaries; do not delegate to AI agents without explicit authorisation.
- Prefer existing scripts, dependencies and cached district data. Do not repeat large downloads or broad browser investigations unnecessarily.
- Preserve real geometry, height provenance and unknowns; never invent heights, pedestrian connections, improvements or validation.
- Keep predicted exposure distinct from observations. Road-centre-line routes and entrance access remain unverified. Make no medical safety or globally optimal routing claim.
- Enforce detour and arrival constraints explicitly. Return shortest/no-improvement, unsupported and no-feasible states honestly.

Implementation currently lives under `ShadeShift-Feasibility/`. Reusable modules are in `shadeshift_data/`, the FastAPI interface in `backend/`, assets in `data/processed/district/`, CLI/evaluation scripts in `scripts/`, and tests in `tests/`. `BACKEND_API.md`, `PARTIAL_EXPOSURE.md`, `BUILD_STAGE_1.md`, `BUILD_STAGE_2.md` and their linked executed reports describe actual interfaces. Preserve uncertainty/null recommendations through the API; use one server worker and fail-fast busy handling for shared engine state. Large raw/processed geographic data and cache files remain Git-ignored. Follow dataset attribution and licences.

Use concise progress updates and batch local work where appropriate. Run meaningful tests and real-data checks appropriate to each change. Read the newest user instructions together with the context; earlier audit-only scope was superseded by explicit build authorisation.

The React/Leaflet map lives in `ShadeShift-Feasibility/frontend/`; read `MAP_INTERFACE.md` for run instructions and checked behavior. Keep browser QA in the background and do not show previews/screenshots unless the owner asks. The owner prefers minimal updates and output to conserve their usage allowance.
