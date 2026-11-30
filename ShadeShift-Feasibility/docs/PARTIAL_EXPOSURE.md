# ShadeShift — partial exposure and verification workflow

This report records the partial-exposure stage. The subsequent local API is now implemented; see [BACKEND_API.md](BACKEND_API.md). Its expanded suite passes 73 tests.

This update replaces whole-route exposure rejection with labelled partial results. It does not turn missing structure, height, sidewalk or access data into verified measurements. The full mapped Business Bay boundary and cached geographic data are unchanged; current scope remains sunlight only.

## Executed result

Replayed the **same 27 real OD/time cases** from the historical engine evaluation, with a 120-second maximum detour. All **15/15** previously rejected cases now return partial route exposure, bounds and fingerprints. Structurally modelled walking fractions on those shortest routes range from **92.5% to 95.8%**; this is model applicability, not field accuracy.

Current outcomes: **20 trade-off uncertain, 2 partial-exposure shortest fallbacks, 5 no-improvement**. **Zero** comparisons establish a positive reduction using separated conditional bounds. Earlier point-estimate benefits remain historical calculations, not verified reductions. Unknown-building influence is broad enough that current alternatives overlap the baseline uncertainty range.

Recorded tests: **46 passed**, 0 failures and 0 errors. Synthetic tests exercise partial accounting, unknown reasons, interval comparisons, elevated receiver geometry, review evidence validation, night and bounded departures. Real replay assertions cover detour limits, non-overlapping fingerprint accounting and bound ordering for every returned candidate. Replay plus departure check took **350.8 s**, with **zero new shadow states** and no geographic download.

## Exposure and comparison contract

- Every route retains its ordinary shortest-path baseline. Unmodelled bridge, tunnel, covered and indoor sections remain unknown; other sections are calculated.
- `unmodelled_path_time_s` and `height_unknown_time_s` distinguish structure uncertainty from unresolved-building influence. `unknown_time_s` is their total, not an extra term.
- `sun_time_bounds_s.lower` is modelled sunlight outside unresolved influence; `.upper` includes all unknown daylight duration. These are conditional on route geometry, supplied known-building heights and the simplified shadow model. They are not statistical confidence intervals or a guarantee about actual sunlight. Errors in known heights, sidewalk position and omitted objects are not fully bounded.
- `modelled_sun_time_s` is null when structural exposure is incomplete. `partial_modelled_unshaded_time_s` describes only applicable sections. Do not use it as a whole-route sunlight estimate.
- `improvement_found` requires baseline lower bound minus alternative upper bound >1 second. `trade_off_uncertain` exposes `candidate_for_review` and leaves `recommendation` null. `partial_exposure` keeps the shortest fallback with labelled unknown sections. `no_improvement` is a model-based shortest fallback, not proof that no better real route exists.
- Candidate search ranks the sunlight upper bound, retaining hard walking-detour and arrival constraints. Additional strategies prefer model-supported paths or mapped pedestrian geometry. These are candidate heuristics, not globally optimal routing or calibrated safety scores.
- Departure search uses `sun_time_bounds_s.upper + waiting_penalty * waiting_time_s`. Overlapping results remain `departure_trade_off_uncertain`; the real deadline/wait/detour assertions passed. There is no proven waiting benefit.

## Structures: targeted review, no invented heights

The review file contains **7 source-way targets**: bridge ways 1414376402, 1414376399 and 470187163, plus covered ways 700932965, 700932964, 700932961 and 700932963. The two eastern bridge ways are adjacent mapped segments and may belong to one physical crossing; three way IDs do not establish three physical bridges.

**Verified deck heights applied: 0.** The cached OSM sources have no usable deck elevations. RTA project material confirms canal crossings but does not establish the required elevations for these exact segments. AE7’s published water-referenced clearance for a named bridge is insufficient to establish a matching deck elevation relative to this engine’s ground plane. Source references and original tags remain in `data/processed/district/structure_review.json`. No value was inferred from `layer=1`, and `covered=yes` was not converted to full shade.

The new review loader accepts dated, source-backed verified overrides only. A deck plane must use metres relative to `local_flat_ground_plane` and verified-open shelter status; all ways making up a simplified edge need consistent evidence. It projects building shadows onto that receiver plane while flagging omitted bridge superstructure. Verified non-public access can remove an edge. Complex covered/indoor geometry remains unknown pending an appropriate model. The loader validates evidence fields; it cannot independently authenticate a survey.

## Sidewalk priorities

**12 corridors** are ranked for review using affected sampled journeys and source geometry length. Their source IDs, tags and nearby existing mapped path IDs are in `outputs/reports/sidewalk_review_queue.json`; real source geometries are in `data/processed/district/verification_priority.geojson`. Nearby paths are candidates for inspection, not automatically connected edges. The preference strategy can use existing mapped pedestrian paths within the detour budget, while retaining centreline flags on road-based segments.

**Verified sidewalk geometry corrections: 0.** A completed repair needs evidence of the actual public pedestrian alignment, crossing and connection; proximity alone is insufficient. Acquisition of survey-quality structure data and on-site access/sidewalk verification remains outstanding. The highest-value next data work is these specific review targets rather than another district-wide download.

## Same requests, before and after

| Journey / UAE departure | Earlier result | Current result | Structure unknown, baseline min | Conditional sun, baseline min |
| --- | --- | --- | --- | --- |
| Metro landside bus-stop access point → Choithrams access point / 10:00 | improvement_found | trade_off_uncertain | 0.0 | 0.0–5.2 |
| Metro landside bus-stop access point → Choithrams access point / 12:00 | improvement_found | trade_off_uncertain | 0.0 | 0.6–8.4 |
| Metro landside bus-stop access point → Choithrams access point / 14:00 | improvement_found | trade_off_uncertain | 0.0 | 4.3–8.4 |
| Al Quoz, Dubai Municipality Center 2 → Dubai Fountain Street 2 / 10:00 | exposure_unavailable | partial_exposure | 2.9 | 17.6–49.6 |
| Al Quoz, Dubai Municipality Center 2 → Dubai Fountain Street 2 / 12:00 | exposure_unavailable | trade_off_uncertain | 2.9 | 14.0–50.0 |
| Al Quoz, Dubai Municipality Center 2 → Dubai Fountain Street 2 / 14:00 | exposure_unavailable | partial_exposure | 2.9 | 8.7–47.4 |
| Al Quoz, Dubai Municipality Center 2 → Business Bay 2 Bus Station 4 / 10:00 | no_improvement | no_improvement | 0.0 | 23.1–48.3 |
| Al Quoz, Dubai Municipality Center 2 → Business Bay 2 Bus Station 4 / 12:00 | no_improvement | no_improvement | 0.0 | 17.5–48.6 |
| Al Quoz, Dubai Municipality Center 2 → Business Bay 2 Bus Station 4 / 14:00 | no_improvement | no_improvement | 0.0 | 16.3–45.8 |
| Business Bay → Business Bay 2 Bus Station 4 / 10:00 | exposure_unavailable | trade_off_uncertain | 3.4 | 15.4–60.7 |
| Business Bay → Business Bay 2 Bus Station 4 / 12:00 | exposure_unavailable | trade_off_uncertain | 3.4 | 19.3–57.6 |
| Business Bay → Business Bay 2 Bus Station 4 / 14:00 | exposure_unavailable | trade_off_uncertain | 3.4 | 8.6–47.3 |
| Barsha Hills Mini Mart → Dubai Fountain Street 2 / 10:00 | exposure_unavailable | trade_off_uncertain | 2.9 | 6.7–42.2 |
| Barsha Hills Mini Mart → Dubai Fountain Street 2 / 12:00 | exposure_unavailable | trade_off_uncertain | 2.9 | 16.0–46.3 |
| Barsha Hills Mini Mart → Dubai Fountain Street 2 / 14:00 | exposure_unavailable | trade_off_uncertain | 2.9 | 6.6–41.2 |
| Empire Heights Towers 2 → Business Bay Metro Bus Stop Landside 1 / 10:00 | improvement_found | trade_off_uncertain | 0.0 | 6.5–44.4 |
| Empire Heights Towers 2 → Business Bay Metro Bus Stop Landside 1 / 12:00 | improvement_found | trade_off_uncertain | 0.0 | 13.6–41.8 |
| Empire Heights Towers 2 → Business Bay Metro Bus Stop Landside 1 / 14:00 | improvement_found | trade_off_uncertain | 0.0 | 4.8–35.4 |
| Al Quoz, Dubai Municipality Center 2 → 8 Boulevard Walk Tower 2 / 10:00 | exposure_unavailable | trade_off_uncertain | 3.4 | 2.3–30.6 |
| Al Quoz, Dubai Municipality Center 2 → 8 Boulevard Walk Tower 2 / 12:00 | exposure_unavailable | trade_off_uncertain | 3.4 | 3.8–32.0 |
| Al Quoz, Dubai Municipality Center 2 → 8 Boulevard Walk Tower 2 / 14:00 | exposure_unavailable | trade_off_uncertain | 3.4 | 0.2–29.2 |
| Volante Dubai Tower 1 → Dubai Fountain Street 2 / 10:00 | exposure_unavailable | trade_off_uncertain | 2.9 | 7.2–32.8 |
| Volante Dubai Tower 1 → Dubai Fountain Street 2 / 12:00 | exposure_unavailable | trade_off_uncertain | 2.9 | 11.9–34.1 |
| Volante Dubai Tower 1 → Dubai Fountain Street 2 / 14:00 | exposure_unavailable | trade_off_uncertain | 2.9 | 1.4–29.1 |
| Al Quoz, Dubai Municipality Center 2 → World Cut Steakhouse / 12:00 | no_improvement | no_improvement | 0.0 | 0.0–12.4 |
| Business Bay Metro Bus Stop Landside 1 → Cafe Premiere / 12:00 | improvement_found | trade_off_uncertain | 0.0 | 0.0–1.4 |
| Lillian Tower 2 → The Health Spot Cafe / 12:00 | no_improvement | no_improvement | 0.0 | 1.1–4.9 |

## Visual evidence

![Partial route exposure](../outputs/maps/partial_exposure_evidence.png)

## Reproduce locally

From `ShadeShift-Feasibility/`:

```powershell
& '.\.venv\Scripts\python.exe' -m pytest tests -q --junitxml=outputs/reports/partial_exposure_tests.xml
& '.\.venv\Scripts\python.exe' scripts/prepare_structure_review.py
& '.\.venv\Scripts\python.exe' scripts/evaluate_partial_exposure.py
& '.\.venv\Scripts\python.exe' scripts/report_partial_exposure.py
```

The preparation script rebuilds review templates from cached source data and preserves existing `verified_overrides`. Evidence: `outputs/reports/partial_exposure_{evaluation,scenarios,example}.json`, `partial_departure_example.json`, `partial_exposure_tests.xml`. Historical `ENGINE_EVALUATION.md` and earlier JSON remain unchanged for comparison. No frontend or HTTP API is implemented yet.
