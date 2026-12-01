# ShadeShift — local backend API

The API calls the existing Business Bay engine and cached data. It serves real coverage, buildings, ground-plane shadows, route comparisons and bounded departure search. Unknown exposure, height provenance, access flags and null recommendations remain intact. The subsequent [map interface](MAP_INTERFACE.md) is implemented and served at `/` after building `frontend/` and restarting the server.

## Start

For a teammate's fresh clone, follow [TEAM_BACKEND_SETUP.md](TEAM_BACKEND_SETUP.md): install the separate prepared-data archive with `scripts/handoff_data.py`, then run its `check` command. Source code alone does not contain the ignored district assets.

Run from `ShadeShift-Feasibility/`:

```powershell
& '.\.venv\Scripts\python.exe' -m uvicorn backend.app:app --host 127.0.0.1 --port 8000 --workers 1
```

Open [interactive API documentation](http://127.0.0.1:8000/docs). Expand an endpoint, select **Try it out**, enter its inputs and select **Execute**. This is an API testing interface, not the finished ShadeShift map. Swagger's browser assets use a CDN; the calculation endpoints and [OpenAPI JSON](http://127.0.0.1:8000/openapi.json) use local data without external requests. [Health](http://127.0.0.1:8000/health) confirms the dataset loaded.

For a fresh environment, install `requirements.txt` and prepare the district assets as described in [BUILD_STAGE_1.md](BUILD_STAGE_1.md). Missing data causes a startup failure; the server never silently downloads geography. Restart after changing prepared data or structure-review overrides. Stop a terminal-launched server with Ctrl+C. Use one worker: the computation lock and shadow memory cache are process-local. This is a local prototype, not a deployed multi-user service.

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Ready status, dataset hash, API version |
| GET | `/api/coverage` | Business Bay boundary, dataset metadata, licences, graph coverage, model limits and uncertainties |
| GET | `/api/buildings` | District-intersecting building GeoJSON with all stored height/source/quality attributes |
| GET | `/api/map-context` | Cached water, deduplicated graph geometries and mapped place features for the offline vector map |
| GET | `/api/shadows` | Calculated shade and separate unknown-building influence GeoJSON |
| POST | `/api/routes/compare` | Same-departure shortest baseline and evaluated alternatives |
| POST | `/api/departures/optimise` | Bounded route/departure search under arrival, wait and detour constraints |

All `/api/` successes return `{ "request_id": "...", "dataset_id": "...", "result": {...} }`. Coordinates and GeoJSON use WGS84 **longitude, latitude**. Lengths are metres, durations are seconds, solar angles are degrees. The dataset hash identifies shadow inputs; mode and structure-review counts are returned separately and must not be inferred from that hash. Cache keys additionally identify time, scenario and receiver plane.

### Coverage and building data

`GET /api/coverage` returns the actual boundary, its bounding box, `Asia/Dubai`, coordinate order, units, model limits, dataset attribution and known limitations. Connectivity/height percentages describe data availability, not surveyed accuracy. Inspect `result.metadata.summary` for district-wide statistics.

`GET /api/buildings?bbox=55.26,25.18,55.28,25.20` filters buildings intersecting that viewport and the district. Default is the full district. Whole footprints are retained at viewport/district edges; intersecting geometry can extend outside the boundary. The 2.2 km external building buffer remains available to shadow computation without sending all 24,139 buffered footprints to the browser. Unknown attributes remain JSON null. Preserve source/estimated/quality fields and attribution in future building popups.

### Shadows

`GET /api/shadows?timestamp=2026-11-30T12:00:00%2B04:00&height_scenario=central`

The plus sign in a query timestamp must be URL-encoded as `%2B`; Swagger and normal query-parameter libraries handle this automatically. Optional `bbox=west,south,east,north` clips returned shadow geometries to the viewport and district. `height_scenario` is `central`, `lower` or `upper`; these are documented sensitivity scenarios, not confidence intervals.

`result` is a FeatureCollection with `state`, `requested_timestamp`, representative `solar.timestamp`, scenario, receiver plane and bucket metadata. Feature `properties.role` distinguishes `modelled_shade` from `unknown_building_influence`. **Never render the latter as confirmed shade.** Ground-plane snapshots use centred five-minute buckets, up to 150 seconds from the requested time. Route exposure separately follows the walker through changing shadows. At night, `state=night` and features are empty. Daylight below 25° returns an explicit error under the current buffer contract.

### Route comparison

Paste this into `/api/routes/compare` in the documentation:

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

Optional `arrival_deadline` is another offset-aware ISO timestamp. API detour limits are 0–1,800 seconds; default 120. The `screening` graph includes flagged road-centre-line geometry. `mapped_paths` uses separately mapped pedestrian geometry and can return no path because coverage is fragmented. Access association is bounded at 100 m, with explicit unverified gaps excluded from time/exposure. Up to six nearby candidates (within 25 m of the nearest eligible distance) are tried for connectivity. GPS accuracy remains limited to 35 m. See `ACCESS_ROUTING_FIX.md`; historical dataset metadata may still record the former 35 m policy.

`result` retains the existing engine fields: `baseline`, `candidates`, `balanced`, `best_evaluated_candidate`, `mapped_geometry_preferred_alternative`, access points, route GeoJSON, duration, exposure fingerprints, height provenance, bounds, detour and certainty. These are not filtered into invented summaries. See [PARTIAL_EXPOSURE.md](PARTIAL_EXPOSURE.md) for exact exposure semantics.

| `result.status` | Frontend handling |
| --- | --- |
| `improvement_found` | Positive separation of conditional bounds; still label model assumptions |
| `trade_off_uncertain` | `recommendation` is null; show `candidate_for_review` as an uncertain alternative |
| `partial_exposure` | Shortest fallback with unmodelled sections; do not show a full-route point estimate |
| `no_improvement` | Keep shortest route under the evaluated model/candidates |
| `no_feasible_arrival` | No recommendation under the requested deadline |

Bounds assume mapped geometry and supplied known-building heights. They do not fully bound their real-world errors, missing trees or other omitted objects. No guaranteed route improvement or field-verified navigation is implied. `modelled_sun_time_s` remains null for structurally incomplete exposure; never replace it with zero.

### Departure optimisation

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

Optional `latest_departure` narrows the window. Maximum wait is 7,200 seconds; step is an integer 60–900 seconds; at most 25 candidate departures are accepted. Waiting penalty is finite and between 0 and 10. Objective is `sun_time_bounds_s.upper + waiting_penalty * waiting_time_s`. Departure search currently uses the central height scenario, matching the CLI.

`recommendation_found`, `departure_trade_off_uncertain` and `no_feasible_departure` preserve the existing engine contract. Uncertain plans are in `candidate_for_review`, with `recommendation=null`. Same-departure and earliest-shortest baselines are separate. Display the objective and uncertainty without promising that waiting will help.

## Validation and request handling

- All input timestamps require an explicit UTC offset and are normalised to Asia/Dubai. Unknown body fields, invalid coordinates, non-finite values and excessive budgets are rejected.
- Invalid/unsupported requests return HTTP 422 with `{ "request_id": "...", "error": { "code": "...", "message": "...", "details": ... } }`. Codes include `invalid_request`, `invalid_timestamp`, `unsupported_low_sun`, `out_of_coverage`, `endpoint_on_water`, `no_nearby_path`, `same_access_point`, `no_path`, `invalid_deadline` and `too_many_departures`.
- Feasible calculations with no improvement, uncertainty or infeasible schedules are HTTP 200 results, not transport failures.
- Only one heavy computation runs per process. A competing computation receives HTTP 503 `engine_busy` with `Retry-After: 2`; coverage and health stay available. Unexpected failures return a structured HTTP 500 with a request ID and a local log entry.
- Request IDs and elapsed seconds are returned in `X-Request-ID` and `X-Elapsed-Seconds`. Responses use `Cache-Control: no-store`; internal shadow caches are still reused. A repeated request gets a new request ID.
- Engine work runs in the worker thread pool. Closing/aborting a browser request does not reliably stop an in-progress CPU calculation. The future map must debounce controls, keep only the latest desired request, discard stale responses, and retry busy responses with a bounded delay. No background job queue or cancellation guarantee has been added.
- Development CORS allows `localhost` and `127.0.0.1` on ports 5173 and 3000, GET/POST and Content-Type. Override with comma-separated `SHADESHIFT_CORS_ORIGINS`. `SHADESHIFT_DATA_DIR` can select another already-prepared compatible local package. No authentication or public deployment is included.

## Executed verification

**73 tests passed**, comprising the existing 46 engine/data tests and 27 HTTP contract cases using clearly labelled synthetic geography. Checks include constraints, partial/null exposure, unknown fingerprints, null uncertain recommendations, structured errors, busy/lock release, CORS including failures, building provenance, geographic transformation and OpenAPI. The installed test client emits a deprecation warning about its HTTPX adapter; it did not fail the tests.

Thirteen additional checks ran through the ASGI app using **real cached Business Bay data**. Startup took 1.68 s; the check run took 25.22 s. Building response contained **957 features** including unknown/GBA provenance. Daylight shadows took 0.18 s; a formerly unavailable Volante Dubai Tower 1 → Dubai Fountain Street 2 case at 10:00 took 7.60 s and returned `trade_off_uncertain` with retained structural unknowns. The bounded departure example took 14.83 s and remained `departure_trade_off_uncertain`. Low sun, naive timestamps and outside-district inputs were rejected; an infeasible arrival returned its explicit result. All candidate detour/fingerprint and chosen-plan deadline/wait assertions passed. **Zero new shadow states or geographic downloads** were needed. These are warm-cache observations, not an HTTP latency guarantee.

A real Uvicorn server on `127.0.0.1:8000` also returned HTTP 200 for health, Swagger HTML and calculated shadows. This tests HTTP serving; browser rendering of the Swagger CDN assets was not separately tested.

```powershell
& '.\.venv\Scripts\python.exe' -m pytest tests -q --junitxml=outputs/reports/api_tests.xml
& '.\.venv\Scripts\python.exe' scripts/check_api.py
```

Evidence: `outputs/reports/api_tests.xml`, `api_smoke_check.json`, `api_http_check.json`, `api_route_example.json`, `api_departure_example.json`, `api_shadow_example.json` and `api_openapi.json`. These are executed observations and retained examples, never production response fixtures. The next step is the map and journey controls using this API. The existing geometry, access and height-verification limitations remain.

Access fields include `requested_coordinate`, `coordinate`, `off_network_distance_m`, `access_adjusted`, `selection`, `snap_limit_m` and `last_metre_connection`. Departure responses also retain these fields. For `no_nearby_path`, optional `error.details[]` contains `endpoint` and `suggested_access_point`; choosing that point requires an explicit user action. Suggestions are searched only within 250 m, within the boundary and without crossing mapped water.


## Optional current-conditions badge

`GET /api/conditions` returns the normal response envelope with an independent forecast result. It does not acquire the routing engine lock. `status: available` includes `date`, `timezone`, `valid_at`, `fetched_at`, `cloud_cover_percent`, `is_day`, `sky`, `uv_index_max`, `uv_kind: daily_max_forecast`, and source/licence attribution. UV may be null when the provider lacks it. `status: unavailable` contains no invented values.

Source: https://api.open-meteo.com/v1/forecast, fixed reference25.1888N,55.2705E, Asia/Dubai. Request current cloud_cover/is_day and daily uv_index_max. Success caches15minutes, failures60seconds; concurrent refreshes fail fast. Current forecast steps older than60minutes or future by more than20minutes and daily dates not matching today are rejected. Labels: night from is_day=0; otherwise cloud<20% Sunny,<=50% Partly cloudy,<=80% Mostly cloudy,>80% Overcast. These are forecast context, not live sensor observations or route inputs.
