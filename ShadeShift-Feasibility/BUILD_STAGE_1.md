# ShadeShift build stage 1 — district data and coordinate routing

The full Business Bay mapped community boundary, surrounding shadow-building data and reusable graph assets are prepared locally. Read [DISTRICT_DATA_REPORT.md](DISTRICT_DATA_REPORT.md) for measured coverage, unsupported cases and provenance. This is the first application build stage; the original audit is preserved.

## Query a route from arbitrary coordinates

From this folder:

```powershell
& '.\.venv\Scripts\python.exe' scripts/route_district.py --origin 55.2614374 25.1910917 --destination 55.2668184 25.1927499 --output outputs/reports/my_route.json
```

Arguments are **longitude then latitude**. Replace them with two points inside the district. The command writes route GeoJSON geometry, distance, walking time, access-point snap distances, exposure-support flags and access/geometry uncertainty. Exit code 2 means the request is unsupported; inspect its JSON reason rather than inventing a connection.

`--mode mapped_paths` restricts routing to actual footway/pedestrian/path/steps geometry; many journeys may be disconnected because separate sidewalk geometry is missing. Default `screening` also permits access-filtered road-centre-line geometry, with explicit alignment warnings. `--allow-boundary-halo` opts into a 250 m exterior network halo and reports outside-district distance. The default route stays inside the district.

```python
from shadeshift_data import DistrictRouter, RoutingError

router = DistrictRouter('data/processed/district')
try:
    result = router.route((55.2614374, 25.1910917),
                          (55.2668184, 25.1927499))
except RoutingError as exc:
    print({'status': 'unsupported_request', 'reason': str(exc)})
```

Instantiate once and reuse the router. It reads cached assets and performs no network requests. It currently returns the shortest mapped-distance route. Shade weighting, time-dependent exposure, detour filtering and departure-time search are the next engine stage. Do not label it globally shade-optimal.

## Core files

- `data/processed/district/dataset.json`: app-readable domain, CRS, speed, buffer policy and measured source summary.
- `boundary.geojson`: complete mapped community 346 boundary, not a circle or guessed rectangle.
- `buildings.gpkg` / `buildings.geojson`: source IDs, geometry, raw height/floors, resolved height, provenance, prediction flags, minimum height, duplicate and parent/part roles.
- `walking_inside.graphml`, `walking_halo.graphml`, `walking_mapped_paths.graphml`: metric directed graphs with access and model limitations.
- `coverage_grid.geojson`: clipped 500 m data-gap cells for diagnostics.
- `pois.geojson`: real named OSM node POIs, with level information; entrances are not automatically verified.
- `gba_unmatched_diagnostic.geojson`: unmerged predicted footprints requiring review.

## Important boundaries

Endpoints must be inside Business Bay and within 35 m of eligible mapped geometry. Water endpoints are rejected. The returned journey starts and ends at mapped access points: last-metre connections are unverified and excluded from duration. No line is drawn through a building or canal to force connectivity. Restricted access and explicit pedestrian directions are handled conservatively.

The 2.2 km building buffer assumes height ≤1,000 m and solar elevation ≥25°. A later exposure service must check elevation for the requested date/time and reject unsupported times. Bridge, tunnel, elevated, indoor and covered-path exposure require separate modelling; flags identify those segments. These assets enable an uncertain prototype, not field-verified navigation or medical safety advice.

## Next build stage

Connect this district dataset and route helper to the tested shadow/exposure modules. Evaluate candidate routes under length, direct-sun and balanced objectives, retain a hard walking-detour constraint and compare absolute exposure duration. Apply a spatial index and cached shadow time buckets; do not parse the full raw OSM or GBA tile on each request. Preserve flags in API responses and the eventual UI.

No frontend or account/database infrastructure has been added. Local mixed ODbL / CC BY-NC geographic datasets remain excluded from Git; follow [DATA_SOURCES.md](DATA_SOURCES.md) before redistributing derived data.
