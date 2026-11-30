# Recommended next steps — after feasibility review

**No full product development has been authorised or started.** The verdict is conditional for a small sunlight-only demonstration, not citywide verified navigation.

## Acceptance gates before building the demo

1. Choose Business Bay's Executive Towers/Bay Avenue area and two or three journeys within the audited 600 m circle. Use the named-access-point results to choose a corridor, not to send someone walking. Check actual entrances, gates, crossings, sidewalks and public access with the team/local knowledge or authoritative imagery. Reject any unresolved road-centre-line crossing. Never add a straight connector simply to make a graph route work.
2. Review towers/podiums whose calculated shadows intersect those candidate paths. Record authoritative heights/floors and the exact source/date where available. Preserve OSM, floor estimates, GBA predictions and unknown values separately. GBA's high-rise disagreements preclude treating its 100% field presence as verified height coverage.
3. Resolve parent/part semantics, including podium remainder and minimum heights, for the small selected corridor. Run both policies in the audit and disclose their effect. Do not assign a tower height uniformly to an entire podium footprint.
4. Limit the first demonstration to midday on the audited date, provisionally 12:00–14:00 UAE, and retain the wider building extract. Recalculate the required buffer when date, height assumptions or supported time window changes. The 09:00 and 15:00 screening outputs have stronger buffer limitations. Reject 17:00 winter simulation under the current 10° elevation policy.
5. Re-run the exposure/route checks for the curated corridor. A usable demo requires a meaningful absolute exposure trade-off for at least one verified-access OD, while correctly returning the shortest path when there is no benefit. If these gates cannot be completed promptly, do not describe the prototype as dependable live navigation.

## Minimum sunlight-only implementation

After approval, use a Python/FastAPI service with preprocessed local GeoJSON/GraphML, Shapely/pyproj, Astral and NetworkX. A lightweight map client can then show real buildings, time slider, shortest versus best evaluated route, walking time, direct-sun time, longest continuous sun, a hard detour budget and source-quality labels. Cache per-building swept polygons and spatial unions by supported time bucket; reuse candidates across departure times. Avoid re-reading the full GBA tile during interactions.

Add approximate time-of-arrival evaluation on route segments and a bounded departure-time search before advertising departure recommendations. Evaluate candidates under length, sun and balanced weights, then enforce detour and arrival constraints explicitly. Use the phrase **best evaluated route**, not global optimum. Discretisation and candidate-set limits must remain visible in the technical explanation.

## Effort estimate

These are planning estimates, not measured development times. With 3–4 contributors and the data/algorithm work already supplied, allow roughly **6–10 elapsed hours** for a small working demo after review: 1–2 hours for the corridor/access/height acceptance gates, 2–4 hours for service and time-aware exposure, 2–3 hours for a basic map and route interaction, and 1–2 hours for integrated evaluation, README and demo preparation. Some work can proceed in parallel; do not add these ranges as a promise. Incomplete access/height verification can consume the remaining window and is the principal schedule risk. Set a 90-minute stop/go gate on curating the corridor.

If only 3–4 hours remain, demonstrate static-time comparisons for one curated journey with explicit uncertainty. That is materially narrower than the original departure-deadline product vision and should be pitched honestly.

## Defer

Citywide routing, arbitrary dates/times, unverified endpoint snapping, indoor/elevated networks, tree modelling, full 3D roofs and terrain, calibrated uncertainty, medical/thermal-safety claims, authentication and database infrastructure. Wind, dust, sandstorm, air quality and other environmental features are outside the user's current scope. No LLM or extra ML model is needed to make this sunlight optimisation data-driven.

## Event handoff

Use the supplied deadline December 1, 2026, 08:00 Asia/Dubai, subject to organiser confirmation of the inconsistent guide heading. The team still owns repository naming/sharing, actual team credits, attribution, the pitch PDF and final submission. Avoid claiming novelty for shade routing; the credible proposed distinction is departure-time choice, time-dependent exposure, continuous sunlight and transparent constrained trade-offs, to the extent actually implemented and evaluated.
