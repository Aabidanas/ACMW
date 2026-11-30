# Business Bay — district data build, stage 1

**District-wide acquisition and routing assets are built. Routing support remains conditional on mapped connectivity, endpoint proximity, access and sunlight-model limitations.** This stage expands the original small study circle; its statistics must not be confused with the earlier 94.6% coverage figure. It prepares arbitrary origin–destination graph routing across the district, with explicit unsupported-request errors. A district-wide shade-optimal or time-dependent engine and frontend are not implemented in this stage.

## Boundary and acquisition domain

The service boundary is the complete [OSM Business Bay relation 18471755](https://www.openstreetmap.org/relation/18471755), version 2, timestamp 2026-11-09T05:26:41Z, associated with Dubai community 346 (Al Khaleej Al Tejari). Its assembled polygon is valid, unmodified and **6.575 km²** in UTM 40N. It was built from the relation’s actual outer/inner member ways, not drawn as a rectangle or approximated by a radius. [Dubai Statistics Center](https://www.dsc.gov.ae/Report/DSC_SYB_2024_01_02.pdf) independently identifies community 346 as Business Bay and reports a rounded 6.6 km². This corroborates the identity/scale, not legal certification of the OSM geometry. There is no claim of an official cadastral licence for an OSM polygon.

Bounding coordinates [west, south, east, north]: `[55.2496071, 25.1690128, 55.2940679, 25.1964607]`. Buildings are acquired within a **2,200 m** buffer around that polygon: **48.77 km²**. A 1,000 m height ceiling at 25° solar elevation requires 2144.5 m of reach; 2,200 m rounds this upward. The ceiling is an explicit screening assumption. The building dataset supports shadow processing only when solar elevation is **at least 25°**; reject lower-sun times or acquire a larger buffer. Nighttime must be handled separately. Lower solar elevation is not silently capped. The buffer is geometric acquisition sufficiency, not proof that every real building has been mapped or correctly measured.

Acquisition reused 5 cached source extracts and made 27 bounded API requests for missing coverage. Successful new raw tile files total 87.8 MB. Requests were serial, cached and spaced; oversize requests have bounded adaptive subdivision. OSM elements are merged by type/ID and latest version using a local SQLite index. Query rectangles cover the buffer with 0.000 m² uncovered in the projected coverage check. No new GBA tile was downloaded: the previously downloaded official split files were cropped once and cached as GeoPackage.

The graph includes a separately labelled 250 m boundary halo for optional near-boundary routes. The default graph stays within the district (a 0.5 m numerical tolerance is used when validating complete polylines). Requests must start/end inside the district. Halo use is opt-in and reports outside-district length. This avoids silently depending on a citywide graph or inventing boundary connections.

## Actual building-height coverage

| Layer / domain | Features | Parent footprints | Parts | OSM explicit | Floor estimates | GBA estimates | Unknown | Usable % | Area-weighted % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OSM district | 957 | 627 | 330 | 383 | 121 | 0 | 453 | 52.7 | 69.3 |
| Combined district | 957 | 627 | 330 | 383 | 121 | 388 | 65 | 93.2 | 87.3 |
| Combined district + buffer | 24139 | 23461 | 678 | 1624 | 388 | 5227 | 16900 | 30.0 | 55.3 |

Counts are footprint/part features intersecting the domain, not unique occupied buildings. Area weighting uses footprint portions inside the district; overlapping parts/parents can double-count land area, so it is explicitly feature-area weighting. Positive explicit height is preferred; otherwise valid floors use 3.2 m/floor. Unknown heights remain null. The resolver parses the previously tested units, rejects invalid/out-of-range values and records raw height/floor tags. Estimates are labelled, never presented as measurements.

Geometry repair found 0 originally invalid features in the retained layer. There were 73 exact normalised geometry groups and 17 conflicting duplicate-height groups. Duplicate resolution prefers explicit height over floor estimate, preserves aliases and flags conflicting explicit values; no maximum-height arbitration is used. GBA matching used 6562 intersecting pairs at IoU ≥0.5, with 0 ambiguous OSM and 23 ambiguous GBA features. Missing OSM heights are filled only on unique two-way matches at IoU ≥0.7. Known OSM values and duplicate-height conflicts are not overwritten.

The GBA crop contains 17381 features, 685 intersecting the district. **155** district GBA footprints have no IoU ≥0.5 match and are exported as a diagnostic layer, not silently added to the shadow model. Some may be missing buildings; others may be shape/granularity changes or outdated predictions. One-to-many mismatches remain unresolved.

For 36 core matched pairs with resolved OSM height ≥100 m, the median GBA/OSM ratio is 0.295. This is a source-consistency comparison against imperfect explicit/floor-derived OSM attributes, not survey accuracy. The earlier high-rise disagreement concern therefore remains. Complete height-field presence is not reliable height measurement.

Parent/part modelling excludes 72 parent footprints across the acquisition region when building parts cover more than half the parent. Their podium remainder is explicitly unmodelled; assigning parent maximum height to the whole podium would overstate shade. The core has 853 features eligible for the simplified shadow model after height, construction, minimum-height and parent-role screening. Height coverage and model-eligible feature counts are intentionally separate. No roof/terrain/trees or calibrated uncertainty model is claimed.

## Pedestrian graph and access uncertainty

| Graph | Nodes | Directed edges | Weak components | Largest weak % | Strong components | Largest strong % |
| --- | --- | --- | --- | --- | --- | --- |
| inside | 1645 | 4280 | 21 | 95.8 | 21 | 95.8 |
| halo | 2543 | 6570 | 47 | 89.5 | 47 | 89.5 |
| mapped_paths | 486 | 884 | 69 | 13.0 | 69 | 13.0 |

`inside` is the default district graph. `halo` allows near-boundary excursions explicitly. `mapped_paths` retains only footway/pedestrian/steps/path geometry; it excludes road centre lines even if a sidewalk tag exists, since those lines do not locate the sidewalk itself. This strict diagnostic can be disconnected because separate sidewalks are incompletely mapped; disconnection is not evidence that walking is physically impossible.

**79.3% of default directed edges** use road-based geometry with unverified sidewalk alignment. These can support computational distance screening but cannot substantiate precise sunlight exposure on actual sidewalks. Private/no-foot/permit/customer/destination-only ways are conservatively excluded unless foot permission overrides them. Mapped restricted nodes are removed before simplification. Explicit pedestrian one-way/forward/backward restrictions are honoured; 0 raw directed edges were removed by that rule. Motor-vehicle one-way directions are not blindly imposed on pedestrians. Grade/level/bridge/tunnel/indoor/covered attributes are preserved and marked where the current exposure model is unsupported.

No connection is added where unrelated lines merely cross. Gates without explicit access remain flagged. The graph is simplified while retaining changes in access, sidewalk, level and related attributes. A high component percentage shows topology, not a street-access survey. Bridge/tunnel/elevated/indoor/covered segments can still be routed computationally, but their sunlight result is explicitly unsupported rather than processed as flat outdoor ground.

## Arbitrary origin–destination support

The reusable `shadeshift_data.DistrictRouter` accepts `[longitude, latitude]` points throughout the district. It projects to UTM, snaps to the nearest eligible **edge**, inserts access-point vertices along that actual polyline and splits reciprocal directed edges consistently. It does not connect the user to the street with an invented straight path. Off-network distances are reported; inputs farther than 35 m, outside the district, on mapped water, or in disconnected components return explicit errors. Mapped-water rejection conservatively also excludes endpoints on bridges over water. Entrance/last-metre access remains unverified and is not included in walking duration. The initial route helper minimises graph distance at 1.3 m/s; it does not claim a shade-optimal route.

Named mapped places were selected across a 3×3 district grid and supplemented with transit POIs. 139 named node POIs were extracted; endpoint candidates on non-ground tagged levels were excluded. **18 geographically separated real place pairs** were attempted in both modes. Default screening found routes for **18**, while mapped-path-only mode found **0**. These tests exercise district-wide arbitrary-coordinate support; place snapping does not verify shop entrances.

| Origin → destination | Mode | Result | Distance m | Near-route height usable % | Flags/reason |
| --- | --- | --- | --- | --- | --- |
| Al Quoz, Dubai Municipality Center 2 → Dubai Fountain Street 2 | screening | route_found | 5389.1 | 94.5 | elevation_or_indoor_exposure_unmodelled, public_access_not_explicit, road_centreline_sidewalk_alignment_unverified, sidewalk_tag_missing |
| Al Quoz, Dubai Municipality Center 2 → Dubai Fountain Street 2 | mapped_paths | unsupported | not calculated | not calculated | No eligible mapped path within 35 m; nearest is 143.0 m away |
| Al Quoz, Dubai Municipality Center 2 → Empire Heights Towers 2 | screening | route_found | 5427.6 | 94.4 | elevation_or_indoor_exposure_unmodelled, public_access_not_explicit, road_centreline_sidewalk_alignment_unverified, sidewalk_tag_missing |
| Al Quoz, Dubai Municipality Center 2 → Empire Heights Towers 2 | mapped_paths | unsupported | not calculated | not calculated | No eligible mapped path within 35 m; nearest is 143.0 m away |
| Fuze Caffe → Dubai Fountain Street 2 | screening | route_found | 5290.1 | 94.4 | elevation_or_indoor_exposure_unmodelled, public_access_not_explicit, road_centreline_sidewalk_alignment_unverified, sidewalk_tag_missing |
| Fuze Caffe → Dubai Fountain Street 2 | mapped_paths | unsupported | not calculated | not calculated | No eligible mapped path within 35 m; nearest is 117.4 m away |
| Al Quoz, Dubai Municipality Center 2 → Business Bay 2 Bus Station 4 | screening | route_found | 5172.9 | 93.0 | public_access_not_explicit, road_centreline_sidewalk_alignment_unverified, sidewalk_tag_missing |
| Al Quoz, Dubai Municipality Center 2 → Business Bay 2 Bus Station 4 | mapped_paths | unsupported | not calculated | not calculated | No eligible mapped path within 35 m; nearest is 143.0 m away |
| Fuze Caffe → Empire Heights Towers 2 | screening | route_found | 4894.0 | 90.9 | elevation_or_indoor_exposure_unmodelled, public_access_not_explicit, road_centreline_sidewalk_alignment_unverified, sidewalk_tag_missing, stairs |
| Fuze Caffe → Empire Heights Towers 2 | mapped_paths | unsupported | not calculated | not calculated | No eligible mapped path within 35 m; nearest is 117.4 m away |
| Fuze Caffe → Business Bay 2 Bus Station 4 | screening | route_found | 5074.0 | 93.0 | public_access_not_explicit, road_centreline_sidewalk_alignment_unverified, sidewalk_tag_missing |
| Fuze Caffe → Business Bay 2 Bus Station 4 | mapped_paths | unsupported | not calculated | not calculated | No eligible mapped path within 35 m; nearest is 117.4 m away |
| Business Bay → Business Bay 2 Bus Station 4 | screening | route_found | 5056.1 | 92.3 | covered_path_needs_separate_model, elevation_or_indoor_exposure_unmodelled, public_access_not_explicit, road_centreline_sidewalk_alignment_unverified, sidewalk_tag_missing, stairs |
| Business Bay → Business Bay 2 Bus Station 4 | mapped_paths | unsupported | not calculated | not calculated | No connected mapped route between these access points |
| Business Bay → Dubai Fountain Street 2 | screening | route_found | 4305.7 | 92.7 | covered_path_needs_separate_model, public_access_not_explicit, road_centreline_sidewalk_alignment_unverified, sidewalk_tag_missing, stairs |
| Business Bay → Dubai Fountain Street 2 | mapped_paths | unsupported | not calculated | not calculated | No eligible mapped path within 35 m; nearest is 102.5 m away |
| Business Bay 2 Bus Station 4 → Business Bay Metro Bus Stop Landside 1 | screening | route_found | 5068.3 | 92.4 | elevation_or_indoor_exposure_unmodelled, public_access_not_explicit, road_centreline_sidewalk_alignment_unverified, sidewalk_tag_missing, stairs |
| Business Bay 2 Bus Station 4 → Business Bay Metro Bus Stop Landside 1 | mapped_paths | unsupported | not calculated | not calculated | No connected mapped route between these access points |
| Barsha Hills Mini Mart → Dubai Fountain Street 2 | screening | route_found | 3977.7 | 88.6 | elevation_or_indoor_exposure_unmodelled, public_access_not_explicit, road_centreline_sidewalk_alignment_unverified, sidewalk_tag_missing |
| Barsha Hills Mini Mart → Dubai Fountain Street 2 | mapped_paths | unsupported | not calculated | not calculated | No eligible mapped path within 35 m; nearest is 102.5 m away |
| Business Bay Metro Bus Stop Landside 1 → Dubai Fountain Street 2 | screening | route_found | 4317.8 | 92.8 | public_access_not_explicit, road_centreline_sidewalk_alignment_unverified, sidewalk_tag_missing, stairs |
| Business Bay Metro Bus Stop Landside 1 → Dubai Fountain Street 2 | mapped_paths | unsupported | not calculated | not calculated | No eligible mapped path within 35 m; nearest is 102.5 m away |
| Business Bay → Empire Heights Towers 2 | screening | route_found | 3894.1 | 92.2 | covered_path_needs_separate_model, public_access_not_explicit, road_centreline_sidewalk_alignment_unverified, sidewalk_tag_missing, stairs |
| Business Bay → Empire Heights Towers 2 | mapped_paths | unsupported | not calculated | not calculated | No eligible mapped path within 35 m; nearest is 79.5 m away |
| Empire Heights Towers 2 → Business Bay Metro Bus Stop Landside 1 | screening | route_found | 3906.2 | 92.3 | public_access_not_explicit, road_centreline_sidewalk_alignment_unverified, sidewalk_tag_missing, stairs |
| Empire Heights Towers 2 → Business Bay Metro Bus Stop Landside 1 | mapped_paths | unsupported | not calculated | not calculated | No eligible mapped path within 35 m; nearest is 79.5 m away |
| Barsha Hills Mini Mart → Empire Heights Towers 2 | screening | route_found | 4016.2 | 88.2 | elevation_or_indoor_exposure_unmodelled, public_access_not_explicit, road_centreline_sidewalk_alignment_unverified, sidewalk_tag_missing |
| Barsha Hills Mini Mart → Empire Heights Towers 2 | mapped_paths | unsupported | not calculated | not calculated | No eligible mapped path within 35 m; nearest is 79.5 m away |
| Barsha Hills Mini Mart → Business Bay 2 Bus Station 4 | screening | route_found | 3761.5 | 86.7 | public_access_not_explicit, road_centreline_sidewalk_alignment_unverified, sidewalk_tag_missing |
| Barsha Hills Mini Mart → Business Bay 2 Bus Station 4 | mapped_paths | unsupported | not calculated | not calculated | No connected mapped route between these access points |
| Al Quoz, Dubai Municipality Center 2 → 8 Boulevard Walk Tower 2 | screening | route_found | 3577.4 | 94.0 | elevation_or_indoor_exposure_unmodelled, public_access_not_explicit, road_centreline_sidewalk_alignment_unverified, sidewalk_tag_missing, stairs |
| Al Quoz, Dubai Municipality Center 2 → 8 Boulevard Walk Tower 2 | mapped_paths | unsupported | not calculated | not calculated | No eligible mapped path within 35 m; nearest is 143.0 m away |
| Al Quoz, Dubai Municipality Center 2 → Lake Central Tower 1 | screening | route_found | 3741.3 | 93.4 | elevation_or_indoor_exposure_unmodelled, public_access_not_explicit, road_centreline_sidewalk_alignment_unverified, sidewalk_tag_missing, stairs |
| Al Quoz, Dubai Municipality Center 2 → Lake Central Tower 1 | mapped_paths | unsupported | not calculated | not calculated | No eligible mapped path within 35 m; nearest is 143.0 m away |
| Volante Dubai Tower 1 → Dubai Fountain Street 2 | screening | route_found | 3150.5 | 94.1 | elevation_or_indoor_exposure_unmodelled, public_access_not_explicit, road_centreline_sidewalk_alignment_unverified, sidewalk_tag_missing |
| Volante Dubai Tower 1 → Dubai Fountain Street 2 | mapped_paths | unsupported | not calculated | not calculated | No eligible mapped path within 35 m; nearest is 123.1 m away |

Near-route coverage is calculated for buildings within 100 m of actual route polylines. A separate noon proof identified **126** model-eligible buildings whose swept shadows touch the sampled routes, using source-specific heights and minimum-height handling. Static noon sun durations are only populated for routes without known unsupported exposure segments. Unknown-height influence is unresolved; a 100 m corridor metric alone cannot establish full shadow completeness. Predictions are not observations or medical safety measures. The legacy bus-stop → Choithrams request was also rerun; result: `computational_route_not_field_verified`. Expanded topology, edge snapping, updated access rules and district clipping mean this is not expected to duplicate the earlier small-graph distance.

## Where reliable routing remains unsupported

`coverage_grid.geojson` divides the district into clipped 500 m cells. **44 of 44 cells** have one or more screening gaps: little mapped network, nodes outside the largest component, height-area coverage below 85%, or road-centre-line geometry dominating. These are transparent screening heuristics, not scientifically validated reliability scores or a claim that flagged land is inaccessible; canal/water areas also contain little network. Each cell stores its exact flags and metrics.

Unsupported cases include disconnected endpoint pairs, endpoints beyond the snap threshold, private/permission-limited ways, last-metre/entrance gaps, road centre lines without verified sidewalk positions, unknown/conflicting building heights, omitted podium remainders, unmatched predicted footprints, complex elevated/underground/covered paths, and low-sun timestamps outside the ≥25° acquisition guarantee. The route helper reports computational routes with uncertainty; it does not return a blanket verified/safe label for any district zone.

## Tests and runtime

Recorded geometry and district-routing test run: 28 tests, 0 failures, 0 errors. District cases cover opposite directions on the same edge, multiple edges, exact vertices, off-network distance exclusion, disconnected components, outside/far endpoints, pedestrian direction and mapped-water rejection. Fixtures are synthetic mathematics/topology tests only, never presented as Dubai geographic results. Original shadow/geometry tests are included in this run. A GraphML flag deserialisation issue was found and corrected during testing.

Building/graph build runtime: 332.2 s; route/grid evaluation runtime: 12.6 s. Raw downloads were 114.4 s of request time, plus rate-limit spacing and local merge time. Cached GBA crops and base OSM features prevent repeated full-tile reads on subsequent build runs. No interactive latency benchmark is inferred from these batch times.

## Reproduce and use the assets

From `ShadeShift-Feasibility`, using `.venv/Scripts/python.exe`: run `scripts/build_district_boundary.py`, network-enabled `scripts/acquire_district.py`, `scripts/audit_district.py`, `scripts/evaluate_district.py`, then `scripts/report_district.py`. Run `python -m pytest tests -q --junitxml=outputs/reports/district_router_tests.xml`. Network acquisition is already cached; do not re-download the GBA tile. See `BUILD_STAGE_1.md` for the arbitrary-coordinate CLI and Python interface.

Primary assets: `data/processed/district/boundary.geojson`, `building_acquisition_region.geojson`, `buildings.gpkg`, `buildings.geojson`, the three `walking_*.graphml` files, `walking_edges.geojson`, `walking_nodes.geojson`, `pois.geojson`, `coverage_grid.geojson`, `audit_routes.geojson`, `gba_unmatched_diagnostic.geojson` and `dataset.json`. Diagnostics and route failures are in `outputs/reports/district_*.json`, the match CSV and logs. The district coverage map is linked below.

## Sources and distribution

OSM: © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright), live API snapshot collected November 30, 2026. Boundary is an OSM mapped administrative reference, not a certified government boundary. GBA: Zhu et al. (2025), [official split release](https://github.com/zhu-xlab/GlobalBuildingAtlas), reused cached `e055_n30_e060_n25` files; ODbL polygon component with CC BY-NC 4.0 LoD1 predicted heights. CRS verified as source EPSG:3857 then metric EPSG:32640. Mixed derived-database distribution implications remain unresolved; do not relicense these data as unrestricted code. Raw and processed datasets are Git-ignored. The manifest hashes actual asset contents; original small-area reports remain intact and clearly scoped.

![District-wide coverage](../outputs/maps/business_bay_district_coverage.png)
