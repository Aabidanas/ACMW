# ShadeShift build stage 2 — sunlight routing intelligence

The subsequent local HTTP interface is implemented; see [BACKEND_API.md](BACKEND_API.md) for startup and endpoint contracts. This document describes the reusable engine and CLI.

The working engine combines the prepared district graph with solar position, building shadows, time-dependent exposure, candidate-route search, a hard walking-detour budget and a bounded departure optimiser. It runs locally without geographic downloads or an LLM. **Current uncertainty handling and executed results are in [PARTIAL_EXPOSURE.md](PARTIAL_EXPOSURE.md).** [ENGINE_EVALUATION.md](ENGINE_EVALUATION.md) preserves historical results from before that update.

## Compare routes

From this folder:

```powershell
& '.\.venv\Scripts\python.exe' scripts/sunlight_district.py compare --origin 55.2614374 25.1910917 --destination 55.2668184 25.1927499 --departure '2026-11-30T12:00:00+04:00' --max-detour-minutes 2 --output outputs/reports/comparison.json
```

Coordinates are longitude then latitude. Timestamps require an explicit UTC offset and are normalised to Asia/Dubai. Add `--arrive-by '2026-11-30T12:20:00+04:00'` for a fixed-departure arrival constraint. `--mode mapped_paths` restricts graph geometry, often returning no path because separate sidewalks are incompletely mapped. `--height-scenario lower` and `upper` evaluate heuristic floor/GBA alternatives, not confidence intervals.

## Search a departure window

```powershell
& '.\.venv\Scripts\python.exe' scripts/sunlight_district.py depart --origin 55.2614374 25.1910917 --destination 55.2668184 25.1927499 --earliest '2026-11-30T11:50:00+04:00' --arrive-by '2026-11-30T12:20:00+04:00' --max-wait-minutes 10 --step-minutes 5 --max-detour-minutes 2 --output outputs/reports/departure.json
```

The default maximum waiting budget is 30 minutes; callers can choose 0–120 minutes. At most 25 departures are evaluated. The objective is `sun_time_bounds_s.upper + 0.25 * waiting_time_s`: the explicit waiting penalty discourages excessive waiting. Returned results show waiting time, walking time, estimated arrival, the same-departure shortest-route baseline and the earliest-departure baseline where calculable. Overlapping results return `departure_trade_off_uncertain`, with `candidate_for_review` and no recommendation. No recommendation is fabricated if the deadline cannot be met.

## Python interface

```python
from shadeshift_data.routing_engine import SunlightRouter
from shadeshift_data.departure_optimizer import optimise_departure

engine = SunlightRouter('data/processed/district')  # initialise once, reuse
comparison = engine.compare(origin, destination,
    '2026-11-30T12:00:00+04:00', max_detour_seconds=120)
departure = optimise_departure(engine, origin, destination,
    '2026-11-30T11:50:00+04:00', '2026-11-30T12:20:00+04:00',
    max_wait_seconds=600)
```

Comparisons return baseline, best evaluated candidate, balanced option, geometries, duration/exposure metrics, ordered fingerprints, source counts near the route, endpoint/access flags, candidate count and actual deltas. `improvement_found` requires baseline lower bound minus candidate upper bound >1 second. Overlapping bounds return `trade_off_uncertain`, `recommendation=null` and `candidate_for_review`. Otherwise the shortest fallback is retained. Selection is a bounded candidate heuristic, not a global constrained optimum.

## Exposure fields — read before using the API

- `modelled_sun_time_s`: duration outside shadows of model-eligible buildings, including unresolved-height influence, when all route sections are model-applicable. This **unshaded proxy** is null for structurally incomplete routes. `partial_modelled_unshaded_time_s` retains the applicable sections only; neither is confirmed sunlight or measured radiation.
- `modelled_shade_time_s`: duration intersecting calculated building shadows. Explicit heights are still unverified and estimated heights retain their provenance.
- `unknown_time_s`: total unresolved-building influence plus unmodelled structural time. `height_unknown_time_s` and `unmodelled_path_time_s` separate those reasons. Do not add this total again to an upper bound or full-route proxy.
- `sun_time_bounds_s`: lower is sunlight outside unknown influence, upper adds all unknown daylight duration. Bounds are conditional on mapped geometry and the known-building model; they are not statistical confidence intervals or field guarantees. The optimiser ranks the upper bound to avoid treating unknown time as zero.
- `sun_outside_unknown_envelope_s`: remaining modelled sunlight outside the conservative unresolved-building influence envelope. Still not an observation.
- `fingerprint`: ordered sun/shade/unknown/night segments with start time offset, length, duration and edge quality flags. Its categories sum to walking duration.
- `longest_modelled_unshaded_s`: longest contiguous unshaded proxy stretch, null for structurally incomplete routes. `longest_possible_unshaded_s` includes all unknown portions; `longest_sun_outside_unknown_envelope_s` is separate. None is a medical safety metric.
- Nighttime has zero direct-sun proxy and a separate `night_time_s`, not an invented daylight shadow or 100% shade classification.

Unknown-building influence uses a conservative swept bounding-box envelope under the dataset's declared 1,000 m ceiling. **This is not an assigned building height or a predicted shadow.** It can be very broad, so unknown exposure may dominate. The actual known-building shadows still use the tested concavity-preserving sweep. The 100 m provenance corridor is only a proximity diagnostic, not exhaustive influence coverage.

## Time, caching and unsupported results

The walker is evaluated along actual oriented edge polylines in chunks no longer than 30 seconds, using shadows from centred five-minute buckets (up to 2.5 minutes representative-time error). Solar position uses the pilot centroid; geometric and height errors remain. Cache keys include dataset content hashes, region, model version, date, time bucket, interval and height scenario. Cached WKB remains local/Git-ignored. No geographic API is called on a route request.

The 2.2 km acquisition buffer supports daylight only at solar elevations ≥25°. Low sun and invalid/naive timestamps return explicit errors. Nighttime is handled separately. Requests crossing unsupported daylight during the journey can fail explicitly rather than silently clamping shadows.

When the ordinary shortest route contains an unmodelled bridge/tunnel/elevated/indoor/covered segment, the engine keeps the baseline and calculates applicable sections, marking structural portions unknown. A shortest fallback returns `partial_exposure`; a competing route with overlapping bounds returns `trade_off_uncertain`. Source-backed receiver-plane overrides are supported, but no actual deck heights have been verified. Other states include `no_improvement`, `no_feasible_arrival`, `no_feasible_departure`, no-path and out-of-coverage errors. Road-centre-line geometry and last-metre entrance access remain unverified even when exposure computations succeed.

## Validate and evaluate

```powershell
& '.\.venv\Scripts\python.exe' -m pytest tests -q --junitxml=outputs/reports/sunlight_engine_tests.xml
& '.\.venv\Scripts\python.exe' scripts/evaluate_sunlight_engine.py
& '.\.venv\Scripts\python.exe' scripts/report_sunlight_engine.py
& '.\.venv\Scripts\python.exe' scripts/evaluate_partial_exposure.py
& '.\.venv\Scripts\python.exe' scripts/report_partial_exposure.py
```

The historical evaluation covers 24 OD/time scenarios plus three targeted ground-route cases. The partial-exposure replay covers the same 27 requests: all 15 previously unavailable cases return partial results; outcomes are 20 uncertain trade-offs, two partial shortest fallbacks and five no-improvements. No positive reduction is established by separated conditional bounds. That stage passed 46 tests; the expanded engine/API suite now passes 73. Keep historical outputs for comparison rather than rerunning their old reporting assumptions. Cold shadow generation and route evaluation are profiled; cache warm-up is appropriate for a live demo. The local API is implemented; the next integration stage is the map using actual results, visible uncertainty, request debouncing, loading states and stale-response protection. No frontend has been built. Weather, wind, dust and sandstorm features remain out of scope.
