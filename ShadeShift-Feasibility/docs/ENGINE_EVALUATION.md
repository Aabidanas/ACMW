# ShadeShift — district sunlight engine, executed evaluation

The engine is implemented and runs on the real full-Business-Bay data package. It supports arbitrary eligible district endpoints, shortest/sun-focused/balanced candidates, time-dependent exposure, a hard detour constraint, continuous exposure fingerprints and bounded arrival-deadline departure optimisation. Outputs remain computational predictions with height and access limitations; they are not verified navigation or medical guidance. There is no frontend or HTTP API in this stage.

## Context followed

The root `CONTEXT.md` and original attached brief were read. The owner’s newer instructions authorise building after the initial audit, specify the full 6.57 km² district and restrict current work to sunlight. One active human developer is assumed. Existing libraries, cached data and tested geometric sweeps were reused; no LLM, trained ML model, live geographic download, weather, wind or dust feature was added. Root context status is updated with measured implementation evidence.

## Executed tests and realistic scenarios

The recorded test suite has **35 tests**, **0 failures** and **0 errors**. Tests include original mandatory shadow mathematics, concave/MultiPolygon/invalid geometry, CRS and height parsing; arbitrary-coordinate and directed-edge snapping; unknown/night/time-dependent exposure; zero baseline sunlight; hard detour rejection; shortest fallback; deadlines and bounded/no-feasible departure windows. Synthetic fixtures are explicitly unit-test-only. Real geographic evaluation is separate below.

Actual evaluation: **24 scenarios** from eight real place pairs at 10:00, 12:00 and 14:00 UAE on November 30, 2026. **9** were exposure-computable: **6** had a >1-second modelled improvement and **3** returned the shortest route. **15** were unsupported rather than assigned fabricated exposure values. These are selected pilot scenarios, not a statistically representative citywide sample.

Among computable scenarios, mean unshaded-proxy reduction was **268.9 s**, median **200.3 s**, with mean additional walking **49.1 s**. Comparisons use the same departure time and graph baseline. The proxy includes unresolved-height influence and is not confirmed direct sunlight. Unsupported cases are excluded from these averages and retained in the table. Median measured scenario latency was **3.8 s**, maximum **97.1 s**, including cold cache work. Batch time: **423.5 s**.

| Pair / departure UAE | Outcome | Sun-proxy reduction s | Extra walk s | Candidate count |
| --- | --- | --- | --- | --- |
| 1: Metro landside bus-stop access point → Choithrams access point / 10:00 | improvement_found | 118.7 | 46.9 | 6 |
| 1: Metro landside bus-stop access point → Choithrams access point / 12:00 | improvement_found | 255.2 | 27.4 | 8 |
| 1: Metro landside bus-stop access point → Choithrams access point / 14:00 | improvement_found | 200.3 | 93.3 | 10 |
| 2: Al Quoz, Dubai Municipality Center 2 → Dubai Fountain Street 2 / 10:00 | exposure_unavailable | unavailable | unavailable | — |
| 2: Al Quoz, Dubai Municipality Center 2 → Dubai Fountain Street 2 / 12:00 | exposure_unavailable | unavailable | unavailable | — |
| 2: Al Quoz, Dubai Municipality Center 2 → Dubai Fountain Street 2 / 14:00 | exposure_unavailable | unavailable | unavailable | — |
| 3: Al Quoz, Dubai Municipality Center 2 → Business Bay 2 Bus Station 4 / 10:00 | no_improvement | 0.0 | 0.0 | 3 |
| 3: Al Quoz, Dubai Municipality Center 2 → Business Bay 2 Bus Station 4 / 12:00 | no_improvement | 0.0 | 0.0 | 3 |
| 3: Al Quoz, Dubai Municipality Center 2 → Business Bay 2 Bus Station 4 / 14:00 | no_improvement | 0.0 | 0.0 | 3 |
| 4: Business Bay → Business Bay 2 Bus Station 4 / 10:00 | exposure_unavailable | unavailable | unavailable | — |
| 4: Business Bay → Business Bay 2 Bus Station 4 / 12:00 | exposure_unavailable | unavailable | unavailable | — |
| 4: Business Bay → Business Bay 2 Bus Station 4 / 14:00 | exposure_unavailable | unavailable | unavailable | — |
| 5: Barsha Hills Mini Mart → Dubai Fountain Street 2 / 10:00 | exposure_unavailable | unavailable | unavailable | — |
| 5: Barsha Hills Mini Mart → Dubai Fountain Street 2 / 12:00 | exposure_unavailable | unavailable | unavailable | — |
| 5: Barsha Hills Mini Mart → Dubai Fountain Street 2 / 14:00 | exposure_unavailable | unavailable | unavailable | — |
| 6: Empire Heights Towers 2 → Business Bay Metro Bus Stop Landside 1 / 10:00 | improvement_found | 736.2 | 114.5 | 8 |
| 6: Empire Heights Towers 2 → Business Bay Metro Bus Stop Landside 1 / 12:00 | improvement_found | 660.8 | 106.2 | 12 |
| 6: Empire Heights Towers 2 → Business Bay Metro Bus Stop Landside 1 / 14:00 | improvement_found | 449.2 | 53.9 | 9 |
| 7: Al Quoz, Dubai Municipality Center 2 → 8 Boulevard Walk Tower 2 / 10:00 | exposure_unavailable | unavailable | unavailable | — |
| 7: Al Quoz, Dubai Municipality Center 2 → 8 Boulevard Walk Tower 2 / 12:00 | exposure_unavailable | unavailable | unavailable | — |
| 7: Al Quoz, Dubai Municipality Center 2 → 8 Boulevard Walk Tower 2 / 14:00 | exposure_unavailable | unavailable | unavailable | — |
| 8: Volante Dubai Tower 1 → Dubai Fountain Street 2 / 10:00 | exposure_unavailable | unavailable | unavailable | — |
| 8: Volante Dubai Tower 1 → Dubai Fountain Street 2 / 12:00 | exposure_unavailable | unavailable | unavailable | — |
| 8: Volante Dubai Tower 1 → Dubai Fountain Street 2 / 14:00 | exposure_unavailable | unavailable | unavailable | — |

## Real worked example

Additional ground-route checks were selected independently of exposure benefit, using real transit/POI locations and model-supported shortest paths. These are targeted functionality checks, not representative success-rate sampling. Selection policy: Up to three real transit-to-POI pairs 250–1200 m apart, spatially separated by 500 m; ordinary shortest route must be model-supported. No selection by sunlight improvement.

| Additional real journey at noon | Outcome | Proxy reduction s | Extra walk s |
| --- | --- | --- | --- |
| Al Quoz, Dubai Municipality Center 2 → World Cut Steakhouse | no_improvement | 0.0 | 0.0 |
| Business Bay Metro Bus Stop Landside 1 → Cafe Premiere | improvement_found | 2.7 | 16.1 |
| Lillian Tower 2 → The Health Spot Cafe | no_improvement | 0.0 | 0.0 |

Total real route/time comparisons including these checks: 27. The original 24-case stress results and averages above remain separately reported.

| Metric | Shortest mapped route | Best evaluated route |
| --- | --- | --- |
| Distance m | 1049.8 | 1085.4 |
| Walking duration s | 807.5 | 834.9 |
| Modelled unshaded proxy s | 501.0 | 245.9 |
| Modelled shaded duration s | 306.5 | 589.0 |
| Unshaded duration flagged unknown s | 462.7 | 205.6 |
| Longest modelled unshaded stretch s | 203.3 | 86.0 |

This is the bus-stop-access-point → Choithrams-access-point request at 2026-11-30T12:00:00+04:00. The engine evaluated 8 feasible candidates. Actual modelled proxy reduction: 255.16 s (50.93%); extra walking: 27.41 s ≤120 s. Shared-length overlap: 0.047. It differs from the original static/small-graph example because it uses expanded topology, edge snaps, centred time slices and time-dependent walking. No older percentage is hardcoded.

## Interpretation of unknown exposure

Fingerprints partition actual route distance/time into modelled shade, sun outside an unknown-height influence envelope, unknown, and night. The optimiser uses all unshaded model time (`modelled_sun_time_s = sun_outside_unknown_envelope_s + unknown_time_s` for supported daylight), so missing information never receives a false zero-exposure reward. Unknown duration is a subset of that proxy, not an extra term to add again. Missing-height/omitted-parent envelopes use a conservative bounding-box sweep under the declared 1,000 m ceiling; this is potential influence, not an assigned height or predicted shadow. Broad unknown fractions are expected and must remain visible in the UI. Known-building shade is also modelled from unverified/estimated attributes, not observed truth.

## Algorithms and constraints

Real directed graph access points are inserted along existing polylines. Candidate generation uses distance, walking-plus-unshaded cost and unshaded cost with a small positive walking tie-breaker, at departure and estimated mid-journey times. Up to three paths per strategy/snapshot are generated by default. Every candidate is explicitly filtered to walking time ≤ ordinary shortest time + user detour, then evaluated along the journey; an optional deadline is enforced. Balanced selection is retained separately. Improvements ≤1 s return the shortest route. Zero exposure has no percentage division; route overlap and actual deltas are calculated. This is a bounded best-evaluated heuristic, not a guaranteed globally optimal constrained route.

Every actual edge is traversed in ≤30 s chunks; midpoint reach time selects a centred five-minute shadow bucket. Representative shadow-time error can be up to 2.5 minutes plus within-chunk approximation. Global pilot-centroid solar position, flat terrain and extruded roofs remain approximations. Known footprints use the tested non-convex sweep, minimum-height translation and unioned overlaps. Cache keys include dataset content, region, algorithm version, date, bucket interval, timestamp and height scenario. Prepared geographic data is reused without network requests.

When the ordinary shortest path contains elevated, underground, indoor or covered edges outside the model, the engine returns `exposure_unavailable` with the distance baseline and no invented sunlight reduction. This preserves a fair baseline rather than silently redefining “shortest” to favour an improvement. Such failures may be frequent on cross-canal journeys. Road-centre-line and last-metre/access flags remain even for computable routes. Low sun below 25° is rejected under the current buffer contract; nighttime is separate.

## Departure-time optimisation

The real bounded-window example returned `recommendation_found` over 3 evaluated departures, earliest 2026-11-30T11:50:00+04:00, deadline 2026-11-30T12:20:00+04:00, waiting budget 600 s, detour budget 120 s. Objective: `modelled_sun_time_s + waiting_penalty * waiting_time_s` with waiting penalty 0.25. Deadline and detour assertions passed for the chosen route where present. Earliest-shortest and same-departure-shortest comparisons are kept separate, and no recommendation is returned when none is feasible.

| Departure | Outcome | Waiting s | Sun-proxy s | Estimated arrival |
| --- | --- | --- | --- | --- |
| 11:50 | improvement_found | 0.0 | 267.2 | 2026-11-30T12:03:54.907849+04:00 |
| 11:55 | improvement_found | 300.0 | 251.7 | 2026-11-30T12:08:54.907849+04:00 |
| 12:00 | improvement_found | 600.0 | 245.9 | 2026-11-30T12:13:54.907849+04:00 |

## Sensitivity and explicit edge cases

| Height scenario | Outcome | Sun-proxy reduction s | Extra walking s |
| --- | --- | --- | --- |
| central | improvement_found | 255.2 | 27.4 |
| lower | improvement_found | 252.6 | 27.4 |
| upper | improvement_found | 245.5 | 27.4 |

Lower/upper scenarios use 2.8/4.0 m per floor and 80%/120% GBA height, retaining explicit OSM heights. They are heuristic ranges, not calibrated confidence intervals; observed high-rise source differences can be larger. Unknown heights remain null.

| Real request case | Outcome |
| --- | --- |
| winter_low_sun | unsupported_low_sun |
| night | no_improvement |
| zero_detour | no_improvement |

## Profiling and reproducibility

A separate current-code profile generated/read a December 1 noon shadow state in 5.51 s and reran the cached November 30 noon route comparison in 6.32 s. Geometry validity passed. Batch evaluation and this later profile can differ because of cold caches and local concurrent execution. Unknown influence envelopes were vectorised after initial profiling; unsupported baselines now fail before unnecessary shadow construction. Avoid extrapolating these batch measurements into an HTTP latency guarantee.

Run the commands in [BUILD_STAGE_2.md](BUILD_STAGE_2.md). Machine-readable evidence: `sunlight_engine_tests.xml`, `sunlight_engine_scenarios.json`, `sunlight_engine_evaluation.json`, `sunlight_engine_example.json`, `departure_engine_example.json`, `sunlight_engine_sensitivity.json` and `sunlight_engine_profile.json`. Logs are under `outputs/logs/`. The remaining highest-priority step is a small API and map integration with visible unknown/access states, asynchronous loading, time-slider debounce and stale-response protection. No weather or unrelated infrastructure should be added.

## Visual evidence

![Real engine route and fingerprint](../outputs/maps/sunlight_engine_route_and_fingerprint.png)
