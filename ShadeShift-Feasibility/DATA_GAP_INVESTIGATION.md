# Priority data-gap investigation — 30 November 2026

This investigation used cached district data and targeted primary-source checks. It did not change production heights, route topology, exposure semantics, review overrides or the teammate data ZIP. Current route benefits remain uncertain.

## What matters on the actual noon example

The current bus-stop-access-point → Choithrams-access-point comparison was recalculated and remains `trade_off_uncertain`. Its shortest route is affected by **13 unresolved features**, the alternative by **11**, in a representative noon snapshot. Up to four unresolved features influence the same sampled point.

At five-metre midpoint sampling, about 595 m of the shortest route and 285 m of the alternative fall within unresolved-building influence outside modelled shade. These are static snapshot route-metres, not the time-dependent exposure metric, a guaranteed improvement or an estimate of time saved. Per-building sampled influence was checked against the actual cached unknown envelope.

The highest priorities below are ranked by metres having a single unresolved contributor in that snapshot, summed over the two routes. Shared route sections can count in both routes. These values cannot be added as predicted sunlight savings: resolving a feature could reveal either sun or shade, and other times/building errors remain.

| Priority | Cached OSM feature | Main issue | Sole-influence route-metres, combined |
| --- | --- | --- | --- |
| 1 | [Bugatti Residences, way 1528707146](https://www.openstreetmap.org/way/1528707146) | Construction-tagged parent outline with unresolved remainder and many mapped parts | 115 m |
| 2 | [Office on Al A'amal Street, way 723560004](https://www.openstreetmap.org/way/723560004) | Parent/podium remainder; parent floor estimate is not a trustworthy maximum for all parts | 55 m |
| 3 | [Commercial building, way 1527622190](https://www.openstreetmap.org/way/1527622190) | Unmodelled parent remainder around mapped parts | 40 m |
| 4 | [Building part, way 1576020499](https://www.openstreetmap.org/way/1576020499) | Duplicate geometry/height conflict; raw 15 m tag is not an independent resolution | 15 m |

The office parent has 21 floors and a 67.2 m floor-based estimate, while intersecting mapped parts include a 93 m explicit height. **Do not use the parent estimate as a maximum to shrink its unknown envelope.** Similarly, a complete tower height cannot automatically be assigned across a low podium outline.

Other contributors include Chic Tower, Polaris, Damac Zada Tower, Park Lane Tower and Peninsula One. Cached Chic Tower and Polaris parent tags indicate construction; some component geometry has its own heights. This requires checking construction-date consistency and parent/part attribution. It does not establish which component height is currently correct, and a future planned height is not evidence of current built form.

## Independent building-source checks

- **Falcon Tower:** [The Skyscraper Center](https://www.skyscrapercenter.com/building/wd/3177) lists architectural height 162.7 m and 41 floors, compared with our explicit OSM 163 m and 42 tagged floors. This closely corroborates the height value, with a floor-count discrepancy to retain. Architectural top is not a surveyed roof/wall surface for shadow modelling. No replacement or field-verification claim was applied.
- **Peninsula One:** [developer Select Group](https://www.select-group.ae/developments/peninsula-one) describes a 36-storey tower, podium residences and waterfront residences over six floors. This supports treating the development as multiple height components. The cached mapped tower part already has a 130 m height, while another footprint remains unresolved. Applying the tower floor count to that whole footprint would not resolve its component identity or actual height.
- **Chic Tower:** [DAMAC's dated construction update](https://www.youtube.com/watch?v=350K1Kly7IU) describes construction progress in August 2025. It supports the need for dated evidence; it does not establish the built height on November 30, 2026. Unverified secondary construction percentages were not adopted.
- A Manazel Al Safa owner-site fetch timed out. No measurement was inferred from the failed request.

The first three targets require current component/roof heights and evidence linking each measurement to its exact polygon. For Bugatti Residences, also check actual construction stage. Keep height source, date, measurement definition and part geometry together. No verified metre heights were obtained for these unresolved components in this bounded investigation.

## Bridges and covered paths

Rechecked all seven source-way targets. Bridge ways 1414376402 and 1414376399 are adjacent eastern mapped segments; no claim of three distinct physical bridges is justified from the three bridge way IDs. Way 470187163 is the western target. Cached tags still provide no deck elevations in metres relative to the model ground plane.

[RTA's canal project description](https://www.rta.ae/wps/portal/rta/ae/home/news-and-media/AllProjects/ProjectDetails/dubai-water-canal?projid=Dubai-Water-Canal) supports canal crossings at project level. [Contractor BESIX](https://besixwatpac.com/projects/bridges-and-tunnels/dubai-canal-bridges) describes three designed bridges, including an S-shaped suspended deck and a twisted truss that itself provides sun protection. Neither source establishes the required exact source-way match, receiver elevation and shelter geometry for our targets. Generic water clearance is not a deck elevation relative to model ground; an arch height is not walking-deck height.

**Action:** obtain a matched section/elevation drawing or comparable dated evidence showing deck, adjacent ground and shelter geometry before enabling an elevation override. Verify the structure's own shading, not only nearby building shadows. Verified overrides remain zero.

Covered way 700932965 is tagged `railway=platform` and `public_transport=platform`. The adjacent small footway/step segments also need station access review. Confirm whether the proposed walk stays in an unrestricted pedestrian passage or enters a platform/paid zone. Current source tags do not settle that question; do not assume public through-access or full shade from `covered=yes`.

## More useful sidewalk priorities

The earlier queue ranked source-way length multiplied by affected sampled pairs. Long source ways can extend far beyond the route actually used. This investigation recalculated priority using the portions actually traversed by the eight original noon shortest-path requests, attributing simplified graph edges back to their source ways with a 0.10 m geometric tolerance.

| Source way | Affected noon pairs | Total traversed route-metres across those pairs |
| --- | --- | --- |
| [687249649](https://www.openstreetmap.org/way/687249649), unnamed canal-side corridor | 2 | 4,744 m |
| [501767470](https://www.openstreetmap.org/way/501767470), Canal Walk | 2 | 2,309 m |
| [966086792](https://www.openstreetmap.org/way/966086792), unnamed corridor | 4 | 1,644 m |
| [1089875142](https://www.openstreetmap.org/way/1089875142), unnamed corridor | 2 | 1,270 m |

Repeated use across different journeys is intentionally counted; these are not distinct metres of sidewalk. Per-pair attributed length was checked not to exceed the source-way length. This is a review-priority ranking, not validation that all these geometries are sidewalks. Original queue/evidence remain preserved.

For the short demo journey, the earlier P4 service/forecourt section (way 1095923678) remains a useful local check. Existing January 2023 imagery did not establish continuous public sidewalk access. P3/P5 imagery supports some pedestrian infrastructure but not end-to-end continuity or exact alignment. See `GOOGLE_MAPS_ROUTE_CHECK.md`; the old nominal reduction is not current verified evidence. No fresh Google imagery was copied or used to generate routing geometry.

## Recommended next backend work

1. Audit parent/part handling for the three highest building targets, preserving unresolved remainders until the geometry/height evidence is adequate. Examine construction-date consistency and duplicate conflicts. Do not replace the 1,000 m influence ceiling with a guessed neighbourhood height.
2. Resolve the metro-platform access question and match the three bridge ways to physical structures before any access/elevation overlay is accepted.
3. Verify actual sidewalk alignments and crossings along the ranked used portions, starting with routes planned for the demo. Proximity to an existing mapped footway is not a connection.
4. Only after a justified change, rebuild affected caches/package and rerun the same route/time evaluations. Report unchanged or uncertain outcomes honestly.

## Evidence and reproduction

From `ShadeShift-Feasibility/`:

```powershell
& '.\.venv\Scripts\python.exe' scripts/investigate_data_gaps.py
```

Outputs: `outputs/reports/priority_data_gap_investigation.json`, `data_gap_reference_route.json` and `outputs/logs/priority_data_gap_investigation.log`. The analysis uses local source XML/SQLite, the prepared graph/buildings and cached central shadows. It generates diagnostic reports only. The full 27-case replay and 83-test suite were not rerun because production data/engine were unchanged; this script checks the sampled envelope accounting and source-way length attribution directly.
