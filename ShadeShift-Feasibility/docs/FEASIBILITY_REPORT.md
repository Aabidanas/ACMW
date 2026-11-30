# ShadeShift — executed sunlight feasibility audit

Generated November 30, 2026 12:57 Asia/Dubai. Submission deadline supplied: December 1, 2026, 08:00 Asia/Dubai. This is an audit, not approval to build the complete product.

## Verdict: CONDITIONAL GO

A technically functioning **small Business Bay sunlight-routing demonstration is feasible**, using downloaded real geographic data and the working geometry/routing pipeline in this folder. An unrestricted Dubai navigation product is not justified by this evidence. Proceed only after the team checks pedestrian access and the heights/parts of the buildings that materially affect one selected corridor. If that verification cannot be completed within a short time box, reduce the claim to an explicitly uncertain geospatial prototype rather than reliable journey guidance.

Business Bay is the strongest tested candidate: its initial walking graph has **99.3%** of nodes in the largest component, and conservative GBA matching increases usable height-field coverage in its 600 m study circle from **72.7% to 94.6%**. This is data availability, not height accuracy. GBA alone has complete local height fields but major disagreements for tall buildings; using it as an authoritative all-building height layer is rejected.

The current scope is **sunlight, building shadows and walking routes only**. Wind, dust, sandstorm and other environmental features are deferred. No frontend, account system, database, pitch or full application was built. No fabricated building heights or invented pedestrian links were used. All route improvements below are model calculations, not observed environmental benefits.

## What was actually executed

Python 3.12.14 was located in the bundled runtime after Python and py were absent from PATH. A workspace-local venv was created and geospatial packages installed; exact versions are in `requirements.txt`. Preflight found approximately 327.7 GB free on C:. Initial sandbox network access failed; subsequent public-source acquisition used the approved network mechanism. No citywide dataset was downloaded: OSM requests were bounded, and the larger GBA acquisition was the smallest official LoD1 tile strategy established for these locations.

Executed: three real OSM extracts; all-three building/network audits; nine screening OD pairs; Overture JLT sample and spatial comparison; official GBA tile/index/schema inspection, actual 648 MB download and all-three local comparisons; solar calculations for November 30, December 1 and June 21, 2026; mathematical and geometry unit tests; real footprint shadows at three supported winter times; static edge exposure and constrained routes; named Business Bay access-point routes; floor/GBA/parent-part sensitivity. Numeric outputs are linked throughout and retained locally.

## Study boundaries and counting units

Centres are the supplied JLT (25.0715, 55.1415), Marina (25.0805, 55.1390) and Business Bay (25.1900, 55.2670). Mapped place context supports those neighbourhood identities. Business Bay here means the Executive Towers/Bay Avenue vicinity, not the entire district. Each walking graph is restricted to a 600 m metric circle. Initial building acquisition is a 1,200 m half-width rectangle; the selected Business Bay shadow proof uses a 1,800 m half-width rectangle. Complete OSM ways and relation context can extend outside a requested rectangle.

**Counts are deduplicated footprint/part features, not unique real-world buildings.** Floors and explicit heights overlap: floor-only estimates below exclude rows already resolved by explicit height. Area weighting sums feature footprint areas; nested parents/parts can overlap, so this is not a dissolved unique-land-area metric. Core metrics include any footprint intersecting the 600 m circle; extraction metrics include the full parsed extract. Neither represents citywide coverage.

## OpenStreetMap coverage

| Core area | Features | Explicit heights | Floors present | Floor-only estimates | Unknown | Usable % | Area-weighted % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| jlt | 114 | 70 | 81 | 11 | 33 | 71.1 | 76.9 |
| marina | 161 | 81 | 112 | 32 | 48 | 70.2 | 60.8 |
| business_bay | 205 | 107 | 137 | 42 | 56 | 72.7 | 77.6 |


| Full extract | Features | Explicit | Floor-only | Unknown | Usable % | Area-weighted % | Invalid before repair | Duplicate geometries |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| jlt | 1008 | 240 | 59 | 709 | 29.7 | 50.6 | 0 | 9 |
| marina | 707 | 264 | 78 | 365 | 48.4 | 59.8 | 0 | 17 |
| business_bay | 1389 | 436 | 158 | 795 | 42.8 | 70.2 | 0 | 43 |


All initial extracted polygons were geometrically valid before repair; identical geometries were removed. Polygon/MultiPolygon counts and every available attribute column are recorded in each `*_coverage.json`. Unit tests exercise repair of a deliberately invalid polygon and MultiPolygon support separately; synthetic shapes used for mathematics are never presented as Dubai observations. Duplicate geometry removal retains one source feature and is not a cadastral entity resolution algorithm. Identical features with conflicting height attributes require manual review before production use.

Positive explicit height values take precedence. Missing values with valid floor counts use 3.2 m/floor for screening, with 2.8–4.0 m/floor variants. No arbitrary default is assigned to unknown buildings. `height_source`, `height_is_estimated`, raw explicit height, floors, building ID, dataset and quality flags are retained. Explicit tags are still unverified attributes. Nonstandard/ambiguous height forms are retained raw for inspection rather than guessed.

| Near baseline routes (100 m) | Features | Usable % | Area-weighted % |
| --- | --- | --- | --- |
| jlt | 71 | 59.2 | 77.3 |
| marina | 143 | 70.6 | 60.4 |
| business_bay | 130 | 67.7 | 74.4 |


This 100 m corridor metric is a proximity diagnostic, not an assertion that only those buildings cast shadows. The conservative potential-influence screening uses distance up to max known height/tan(10°) within the downloaded extract, recorded as `potentially_influential_10deg`; that envelope covers all extracted features in these samples and does not establish completeness outside them. Actual known shadow contributors are counted in the named-route results. For unknown heights no definitive influence exclusion can be established.

## Pedestrian network and route diversity

| Area | Nodes | Directed edges | Weak components | Largest weak % | Largest strong % | Screening ODs | Distinct paths per OD (<80% overlap) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| jlt | 951 | 2466 | 10 | 80.5 | 80.5 | 3 | 3, 1, 2 |
| marina | 479 | 1282 | 8 | 95.4 | 95.4 | 3 | 2, 2, 1 |
| business_bay | 545 | 1508 | 3 | 99.3 | 99.3 | 3 | 2, 1, 1 |


Graph construction uses actual OSM node IDs and ways. Major prohibited highway types, mapped private/no-foot access and pedestrian areas lacking linear topology are excluded; cycleways without explicit pedestrian permission are also excluded. Walking is bidirectional by default, rather than inheriting motor-vehicle one-way rules. Thus strong-component percentages partly reflect the pedestrian bidirectionality modelling choice; they do not independently validate real-world direction/access. Focused tests additionally remove ways touching restricted-access nodes and unsupported pedestrian-direction restrictions.

Alternative count is based on up to eight distance-shortest paths in screening, greedily requiring less than 80% shared length against already selected paths. Shared-length overlap uses undirected simplified graph edge IDs, normalised by the shorter path length. It can miss different node encodings of the same physical path. Broader exposure/balanced candidate generation is used for final route evaluation. Parallel graph edges are collapsed to the shortest geometric edge for candidate search; equivalent parallel sidewalk opportunities can therefore be missed.

| Area | Footway edges | Sidewalk-tagged edges | Bridge-tagged | Tunnel-tagged | Covered-tagged |
| --- | --- | --- | --- | --- | --- |
| jlt | 620 | 56 | 24 | 2 | 2 |
| marina | 318 | 308 | 38 | 10 | 10 |
| business_bay | 328 | 256 | 0 | 2 | 0 |


These are directed-edge counts, often including two directions of one physical path. Many remaining edges are service or road centre lines. Sparse sidewalk/access/level tags do not prove walkability. Marina has bridge/tunnel complexity; JLT has more disconnected components; Business Bay connects well but still contains unverified road crossings and paths. No new crossing, path through a building or shortcut across private property was created. Graph edges that leave the walking circle are removed, and only original shared OSM nodes connect ways; geometric intersections are not automatically made into crossings.

The screening ODs are reproducible graph extremities, not user journeys or accessibility validation. The next section tests named POI access points, while explicitly retaining the entrance gap. BITS campus was not needed as an acquisition fallback and was not audited; no campus coverage claim is made.

## Supplementary sources

**Overture:** the official client downloaded 1220 JLT features from release 2026-11-18.0. Core coverage: 54 explicit heights and 14 floor-only estimates across 129 footprints, 52.7% usable. Full extraction usable coverage: 22.0%. Matching found 997 footprint pairs, 6 one-to-many OSM cases, 14 conflicts over 5 m and only 3 potential unknown-height fills across the extraction. Source records include OSM, so this is not independent confirmation. No Overture values were merged. Building parts and the other two neighbourhoods were not downloaded from Overture after GBA supplied the more informative fallback; their Overture-specific coverage remains unmeasured.

**GlobalBuildingAtlas:** actual tile index intersection identified `africa/e055_n30_e060_n25`. The three official files total 648,090,394 bytes. Source EPSG:3857 was verified in actual polygons. Heights and `var` were joined using source+id+region as in the official script, then polygons transformed into UTM 40N. All three local samples have 100% height-field presence in GBA, but they differ from OSM in footprint granularity and content. The GBA-only polygons component had no intersecting rows; sampled footprints came from its ODbL component.

| Area | GBA core features | GBA height presence % | Combined core usable % | Combined area-weighted % | New core fills | Unknown core after fill |
| --- | --- | --- | --- | --- | --- | --- |
| jlt | 150 | 100.0 | 76.3 | 83.3 | 6 | 27 |
| marina | 172 | 100.0 | 73.9 | 63.1 | 6 | 42 |
| business_bay | 117 | 100.0 | 94.6 | 94.8 | 45 | 11 |


Combined coverage keeps the OSM footprint population fixed. Fill policy: intersection candidates IoU ≥ 0.5; fill only missing OSM heights where the match is one-to-one in both directions and IoU ≥ 0.7. No OSM explicit/floor value is overwritten; no extra unmatched GBA footprints are added. That preserves conservative provenance but can leave useful GBA geometry unused. One-to-many ambiguity and footprint mismatch are not solved by selecting the largest height.

| Area | Matches IoU ≥0.5 | All-extract conservative fills | Median absolute difference vs resolved OSM (m) | Matched OSM heights ≥100 m | Median GBA/OSM high-rise ratio |
| --- | --- | --- | --- | --- | --- |
| jlt | 347 | 47 | 38.5 | 27 | 0.401 |
| marina | 187 | 34 | 50.4 | 31 | 0.455 |
| business_bay | 437 | 213 | 31.4 | 60 | 0.358 |


These differences are a serious high-rise plausibility concern, not a measured GBA error rate. The comparison includes both explicit and floor-derived OSM heights and imperfect spatial matches; neither side is survey ground truth. For Business Bay, the 0.358 median high-rise ratio means blindly replacing OSM would greatly shorten many model shadows. GBA can fill some missing attributes with explicit prediction labels, but cannot be presented as verified tower height. Inspect the largest conflicts and the exact-IoU examples in `gba.json`/match CSVs before trusting route-critical structures.

**Government:** Municipality open-data HTML contains real building/floor dataset links. Actual Dubai Pulse page/API probes returned generic Home – Data Dubai HTML under HTTP 200 or disconnected, not records with geometry/height. Public file acquisition, authentication conditions, relevant schema and licences were not established. This is unresolved access, not proof that the underlying authority has no data. No government dataset is a dependency or was merged. Full source URLs, file sizes, licences and attribution are in `DATA_SOURCES.md`.

## Solar position, coordinates and shadow mathematics

| UAE date/time | Elevation ° | Solar azimuth ° | 20 m shadow length (m) |
| --- | --- | --- | --- |
| 2026-11-30 09:00 | 24.7 | 131.6 | 43.4 |
| 2026-11-30 12:00 | 43.2 | 177.4 | 21.3 |
| 2026-11-30 15:00 | 27.4 | 225.5 | 38.6 |
| 2026-11-30 17:00 | 5.3 | 243.1 | unsupported low elevation / night |
| 2026-12-01 09:00 | 24.6 | 131.6 | 43.7 |
| 2026-12-01 12:00 | 43.1 | 177.3 | 21.4 |
| 2026-12-01 15:00 | 27.3 | 225.3 | 38.7 |
| 2026-12-01 17:00 | 5.3 | 243.0 | unsupported low elevation / night |
| 2026-06-21 09:00 | 44.4 | 81.0 | 20.4 |
| 2026-06-21 12:00 | 84.9 | 107.6 | 1.8 |
| 2026-06-21 15:00 | 53.9 | 276.0 | 14.6 |
| 2026-06-21 17:00 | 27.2 | 284.7 | 38.9 |


Astral calculations use correct coordinates and Asia/Dubai timezone. Sunrise/sunset/solar-noon outputs and before-sunrise/after-sunset checks are in `solar.json`. November 30 solar noon is about 12:07:54; the azimuth is approximately 180°. Summer noon is near overhead, reducing a 20 m building shadow from about 21 m in winter to well below 2 m at 12:00. The full behaviour was computed for both event dates and June 21, not inferred from a weather API.

Mandatory checks passed: 20 m at 45° → 20 m; 30 m at 45° → 30 m; 20 m at 30° → 34.641 m; 20 m at 60° → 11.547 m. Eastward sun casts westward shadow. Unit tests also cover overlapping shadows, invalid polygon repair, MultiPolygon, non-convex footprints, unknown heights, nighttime, low-elevation rejection, height parsing, CRS round trips and continuous sunlight across edge boundaries. **19 pytest tests passed**; machine-readable result: `pytest.xml`.

Geometry uses UTM 40N EPSG:32640 metres. With azimuth clockwise from north, displacement is dx = −L sin(azimuth), dy = −L cos(azimuth), L = h/tan(elevation). The sweep unions the footprint, its translated copy and edge parallelograms, including courtyard edges, rather than taking a convex hull. Overlapping building shadows are unioned once before line intersection. Output GeoJSON is transformed back to EPSG:4326. Synthetic polygons exist only in unit tests.

**Low sun/buffer policy:** elevations ≤0 produce no daytime shadow; 0–10° are rejected instead of clipped to an invented shadow length. Winter 17:00 is about 5.3°, unsupported. At 10°, max known heights imply extra shadow reach about 2,042 m in JLT and 4,696 m in Business Bay. Initial 600 m extra buffers are incomplete. Wider Business Bay collection provides approximately 1,200 m beyond the graph circle; at 12:00 a declared 1,000 m height ceiling implies about 1,063 m reach, fitting that margin. This is a geometric bound under the height ceiling, not proof of complete OSM mapping or truthful heights. At 09:00 an 828 m tower can reach roughly 1.8 km, beyond that margin; 09:00/15:00 remain diagnostic, not fully buffered results. Recompute for every supported date/time; the first live demo should stay near midday.

## Exposure and named-route proof

Actual edge polylines are intersected with the shadow union. Shaded length is clamped to [0, edge length]; unshaded length is the remainder. Constant speed is 1.3 m/s. “Sun time” below means modelled unshaded duration under a clear direct-sun simplification. Unknown buildings, trees, clouds, canopies, actual bridge decks, terrain and thermal conditions are not observations in this model. Missing occluders can inflate unshaded time; wrong tower/podium heights can bias either direction.

The focused proof uses 5092 footprint/part features from the wider extract, retaining 3663 unresolved heights. It conservatively excludes 57 parent footprints where parts cover more than half the area, rather than projecting an entire podium at the parent maximum height. The excluded remainder is not silently given a base height: its occlusion remains unmodelled/uncertain. For parts with explicit positive minimum height, the extrusion is swept between minimum and top height, avoiding a fictitious solid wall to the ground. The broader screening maps predate that parent policy and are labelled diagnostic.

The focused graph removed 2 additional directed edges for restricted-node or unsupported pedestrian-direction cases. No connectivity was invented to recover a route. It tests graph access points near these mapped POIs:

| POI | OSM node | Distance to graph node (m) | Endpoint status |
| --- | --- | --- | --- |
| Business Bay Metro Bus Stop Landside 2 | 13950306651 | 23.9 | requires_entrance_verification |
| Spinneys | 2375973993 | 39.1 | requires_entrance_verification |
| Starbucks | 6513807819 | 16.2 | requires_entrance_verification |
| Choithrams | 6513845885 | 14.4 | requires_entrance_verification |


The bus-stop POI is the **Business Bay Metro Bus Stop Landside 2**, not the Metro platform or a verified station entrance. Reported routes run between graph nodes nearest those POIs; snap distance is not added as a straight walking connector. Entrances, access and crossings remain a manual acceptance gate. These are realistic place-pair candidates, not approved pedestrian journeys.

| UAE time | Destination from bus-stop access point | Shortest m | Shortest walk min | Shortest sun min | Best m | Best walk min | Best sun min | Extra walk min | Sun reduction min (%) | Overlap | Best longest sun min |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 09:00 | Spinneys | 675.9 | 8.67 | 2.03 | 675.9 | 8.67 | 2.03 | 0.00 | 0.00 (0.0%) | 100.0% | 1.79 |
| 09:00 | Starbucks | 844.8 | 10.83 | 5.31 | 847.6 | 10.87 | 2.47 | 0.04 | 2.84 (53.4%) | 64.6% | 1.79 |
| 09:00 | Choithrams | 1026.5 | 13.16 | 6.19 | 1153.2 | 14.79 | 2.90 | 1.63 | 3.30 (53.2%) | 17.0% | 1.79 |
| 12:00 | Spinneys | 675.9 | 8.67 | 4.94 | 675.9 | 8.67 | 4.94 | 0.00 | 0.00 (0.0%) | 100.0% | 3.76 |
| 12:00 | Starbucks | 844.8 | 10.83 | 8.62 | 847.6 | 10.87 | 6.87 | 0.04 | 1.76 (20.4%) | 64.6% | 3.76 |
| 12:00 | Choithrams | 1026.5 | 13.16 | 9.37 | 1119.6 | 14.35 | 5.68 | 1.19 | 3.69 (39.4%) | 47.0% | 2.20 |
| 15:00 | Spinneys | 675.9 | 8.67 | 4.66 | 679.6 | 8.71 | 3.92 | 0.05 | 0.74 (15.9%) | 56.0% | 2.43 |
| 15:00 | Starbucks | 844.8 | 10.83 | 5.37 | 844.8 | 10.83 | 5.37 | 0.00 | 0.00 (0.0%) | 100.0% | 2.43 |
| 15:00 | Choithrams | 1026.5 | 13.16 | 7.78 | 1124.1 | 14.41 | 6.38 | 1.25 | 1.41 (18.1%) | 80.9% | 4.17 |


Candidate generation combines up to 12 paths for each of length, sun + 0.001 × walk time, and walk + sun objectives. Candidates are deduplicated and filtered to **at most 120 seconds extra walking time** before selecting the least modelled sun time. A balanced candidate is separately retained. This is the **best evaluated route**, not a global constrained optimum. Arrival deadlines and time-dependent reach times are not implemented in this static proof. The shortest route is retained and returned wherever no better feasible exposure option exists; improvements are not forced.

| Time / destination | Distinct evaluated candidates | Near-route buildings | Near-route usable % | Near-route area-weighted % | Known shadow contributors | Wider-buffer change in sun on chosen path (s) |
| --- | --- | --- | --- | --- | --- | --- |
| 09:00 / Spinneys | 3 | 29 | 96.6 | 94.5 | 14 | 0.0 |
| 09:00 / Starbucks | 3 | 33 | 97.0 | 94.8 | 23 | -0.0 |
| 09:00 / Choithrams | 4 | 34 | 100.0 | 100.0 | 20 | 0.0 |
| 12:00 / Spinneys | 3 | 29 | 96.6 | 94.5 | 5 | 0.0 |
| 12:00 / Starbucks | 3 | 33 | 97.0 | 94.8 | 7 | 0.0 |
| 12:00 / Choithrams | 3 | 27 | 100.0 | 100.0 | 11 | 0.0 |
| 15:00 / Spinneys | 3 | 36 | 94.4 | 95.1 | 14 | -0.0 |
| 15:00 / Starbucks | 3 | 41 | 95.1 | 95.4 | 13 | -0.0 |
| 15:00 / Choithrams | 2 | 32 | 100.0 | 100.0 | 13 | 0.0 |


Distinct candidates use the same <80% overlap rule; candidate diversity alone does not mean they all meet the detour constraint. Known contributors are buildings whose swept geometry touches/intersects the selected path, not an all-height completeness denominator. Route-relevant usable coverage within 100 m can conceal unknown tall structures farther away. Actual influence completeness for unknown/outside buildings is unresolved.

## Sensitivity and uncertainty

Scenarios are OSM-only heights; combined OSM + conservative GBA fill; low/high floor estimates (2.8/4.0 m per floor) with GBA heights at 80%/120%; and inclusion of parent footprints. These are heuristic sensitivity ranges, **not calibrated confidence intervals**. The observed high-rise source discrepancies can be much larger than ±20%, so passing that range does not establish robustness to all realistic source errors. Explicit OSM height errors were not systematically perturbed.

| Time / destination | Best sun low min | Central min | High min | Route changed low? | Route changed high? | Route changed by parent policy? |
| --- | --- | --- | --- | --- | --- | --- |
| 09:00 / Spinneys | 2.03 | 2.03 | 1.86 | False | False | False |
| 09:00 / Starbucks | 2.47 | 2.47 | 2.31 | False | False | False |
| 09:00 / Choithrams | 2.90 | 2.90 | 2.73 | False | False | False |
| 12:00 / Spinneys | 5.12 | 4.94 | 4.74 | False | False | False |
| 12:00 / Starbucks | 7.05 | 6.87 | 6.67 | False | False | False |
| 12:00 / Choithrams | 5.68 | 5.68 | 5.68 | False | False | False |
| 15:00 / Spinneys | 3.92 | 3.92 | 3.92 | False | False | False |
| 15:00 / Starbucks | 5.37 | 5.37 | 5.37 | False | False | False |
| 15:00 / Choithrams | 6.65 | 6.38 | 5.97 | False | False | False |


Across 9 OD/time groups, low/high assumptions changed the selected path in 0 groups; parent policy changed it in 0 groups. Differences in best route exposure include re-optimisation, so they are not fixed-path confidence intervals. For a fixed geometric example, a 5 m height error at 30° displaces a shadow endpoint by 8.66 m. The final product must display source quality and avoid unsupported precision.

## Tests, timing and observed failures

| Check | Result | Evidence |
| --- | --- | --- |
| Dependencies and real downloads | Passed | requirements.txt; raw_manifest.json; acquisition scripts |
| OSM building geometry / tags | Passed screening; unknown heights remain | *_coverage.json; processed GeoJSON |
| Graph connectivity and alternative generation | Passed computationally; access unverified | osm_summary.json; GraphML; focused_proof.json |
| Mandatory shadow mathematics / geometry / CRS | 19 unit tests passed | pytest.xml |
| Solar dates/times and horizon handling | Passed assertions | solar.json; solar.log |
| Edge exposure and longest continuous sun | Passed executed invariants | focused_proof.json; validation.json |
| Hard detour and exposure bounds | 45 route/scenario cases passed; 540 assertions | validation.json |
| Height / parent-part sensitivity | Executed; stability is not accuracy | validation.json; focused_proof.json |
| Time-dependent segment exposure / departure deadline | Not implemented in this audit | NEXT_STEPS.md |
| Ground-truth shadow and pedestrian-access validation | Not completed; acceptance gate | No observed accuracy claim |
| Government building records | Acquisition unresolved | Generic HTML responses in data/raw |
| BITS campus / Overture Marina and Business Bay | Not tested | No invented coverage figures |
| Weather / dust / wind | Out of scope after clarification | Earlier small probes archived only |


Full OSM audits (including maps/routing/sensitivity) took 343.1 s in the final run: jlt 127.1 s, marina 83.0 s, business_bay 133.1 s. GBA crop/enrichment/comparison took about 385.4 s. Focused proof took 386.3 s. These are batch runtimes in a restricted desktop environment with concurrent work and cold plotting costs; they are not interactive route latency benchmarks. GBA downloads were approximately 11.2 + 35.6 + 19.4 s. Cache cropped data and shadow time buckets; do not put full-tile reading in a request path.

| Failure | Observed classification | Resolution |
| --- | --- | --- |
| python and py not found | Environment/PATH | Located bundled Python; created local venv |
| Sandbox curl connection refused | Network permission | Used explicit approved network execution |
| First curl Overpass response HTTP 406 | Endpoint/request rejection; exact server cause unknown | Retained HTML; tested urllib and alternative servers |
| urllib Overpass primary HTTP 502 | Gateway/server or intermediary; attribution uncertain | Tried other documented public endpoints |
| Kumi / private.coffee read timeouts (~25 s) | Endpoint/network timeout; no syntax success established | Used official main map API bounded extracts |
| Wider OSM box HTTP 400: too many nodes (limit 50000) | Documented main-API request size limit | Four smaller tiles, merged by element type and ID |
| Dubai Pulse HTTP 200 but generic homepage | Content/URL migration or routing issue, not usable dataset | Checked linked pages and public catalogue candidates; no merge |
| Matplotlib cache permission warning | Noncritical cache outside workspace | PNG output succeeded; no effect on model assertions |


No indefinite retry loop was used. Acquisition timeouts, cached successful responses, actual response bodies and downloaded schemas are retained. Logs evolved during execution; raw file hashes and acquisition scripts provide additional traceability, and missing historical log rows are not filled with invented timestamps.

## Visual evidence and deliverables

Open `outputs/maps/business_bay_focused_12.png` first. It includes real footprints, source categories, the walking graph and named access-point route comparison under the part-aware model. Other focused maps cover 09:00 and 15:00 with their stated buffer limitations. The nine `jlt_*`, `marina_*`, `business_bay_*` screening maps show the original broad model for three times. None is a ground-truth shade observation. All maps were generated from downloaded geometries, not a fictional UI.

Machine-readable evidence: `osm_summary.json`, individual coverage/route JSONs, `overture.json`, `gba.json`, GBA match CSVs, `solar.json`, `pytest.xml`, `focused_proof.json`, `validation.json`, `raw_manifest.json`, `dependency_licenses.json`. Cached processed buildings, graphs and predicted shadows are in `data/processed/`. Raw geographic datasets and mixed-licence processed files are Git-ignored. Documentation: `README.md`, `DATA_SOURCES.md`, `NEXT_STEPS.md`; runnable scripts in `scripts/` and meaningful geometry tests in `tests/`.

## Recommended one-day scope and remaining gates

Choose **Business Bay**, initially a curated 400–600 m corridor inside the tested 600 m circle around Executive Towers/Bay Avenue. Use OSM pathways/footprints and supplied explicit heights first, documented floor estimates second, and GBA only for conservatively matched unknowns with clear prediction labels. Do not spend the day integrating Overture or depending on unresolved government downloads. Retain source-specific licences and do not publish a mixed ODbL/CC BY-NC derived database under an unrestricted code licence.

After review, a lightweight Python/FastAPI + Shapely/pyproj + Astral + NetworkX backend with cached local GeoJSON/GraphML is sufficient. A simple map client can be added after acceptance gates. Implement shortest-vs-best-evaluated route, absolute sun/shade minutes, walking/detour constraint, source-quality display and longest continuous sun. Then implement approximate segment reach times and a small departure-time grid with explicit arrival/departure constraints if time permits. This transforms geographic data into an actionable recommendation without a cosmetic chatbot.

Estimated remaining implementation: **6–10 elapsed hours with 3–4 contributors**, conditional on 1–2 hours of access/height curation succeeding; this is a planning judgement informed by the working batch tests, not a measured build duration. Set a 90-minute stop/go gate on curating the corridor. Defer arbitrary-city/time navigation, indoor/elevated/thermal modelling, calibrated accuracy claims and all wind/dust/sandstorm features. If access/route-critical heights remain unresolved, the honest deliverable is an uncertain sunlight-analysis demo; do not promise dependable live navigation. See `NEXT_STEPS.md` for the concrete acceptance checklist.

No full product development has begun. The audit supports a conditional small-scope build decision for user review, not an automatic transition into implementation.

## Targeted verification follow-up

See [VERIFICATION_TARGETS.md](VERIFICATION_TARGETS.md) for all 11 noon shadow contributors, the six towers most affecting the saving, five labelled walking checkpoints, a plan map and 3D footprint extrusions. The six highest-impact towers use explicit OSM height tags. Their names/heights are still unverified. The exact chosen-path sunlight calculation was reproduced from the initial combined crop with matching parent/minimum-height policy. Most importantly, P3–P5 identify road-centre-line segments: the exposure must be re-evaluated along the actual accessible sidewalk positions before the 3.69-minute saving can be called field-verified.
