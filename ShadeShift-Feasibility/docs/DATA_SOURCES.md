# Data sources and attribution

Acquisitions occurred on **November 30, 2026**. See `outputs/reports/raw_manifest.json` for file sizes, SHA-256 hashes, filesystem timestamps and acquisition URLs, and `outputs/logs/source_probes.json` for retained request diagnostics. Raw files preserve the actual responses; HTTP 200 alone was not treated as proof of usable data. Some early console-only probe records were superseded while logging was being developed; the report identifies those failures explicitly rather than inventing missing log rows.

## OpenStreetMap live API snapshot

- Data: OSM building polygons, building parts, `height`, `building:levels`, walking highways and their attributes.
- Source: [main map API](https://wiki.openstreetmap.org/wiki/API_v0.6#Retrieving_map_data_by_bounding_box:_GET_/api/0.6/map).
- Exact query rectangles: `data/raw/study_areas.json`; generated request URLs: `scripts/download_osm.py` and the raw manifest. Original study centres supplied in the brief; they correspond to JLT, Marina and Business Bay. The chosen Business Bay centre covers the Executive Towers/Bay Avenue area, with the mapped Metro landside bus stop near the western edge, not the entire district or Metro complex.
- Method: three approximately 2.4 × 2.4 km rectangles, 600 m network circles. Main API XML contains complete ways and referenced relation/node context, so raw file extent can exceed the rectangle. Wider Business Bay buildings were collected in a 3.6 × 3.6 km rectangle via four tiles. The routing domain remains the original 600 m circle.
- Version: live object snapshot, individual OSM versions/timestamps retained in XML; not a historical November 30 simulation snapshot. The 2026 summer solar calculation does not imply that these buildings existed in June.
- Licence: [ODbL 1.0 and OSM copyright](https://www.openstreetmap.org/copyright). Attribute **© OpenStreetMap contributors**, link the licence, and follow database share-alike requirements where applicable. Software library OSMnx is separately MIT licensed.
- Limitations: crowd-sourced tags are not verified measurements; service/road centre lines dominate parts of the graph; sidewalk, access, level, covered and bridge tags are incomplete. Explicit `height` may include roofs/spires and does not guarantee the height of every point of a footprint. Some distinct features are identical geometry; these were counted and deduplicated for screening. Parent/part overlaps require explicit modelling treatment.
- Height policy: parse positive numeric metres and explicit `m`, `metres`, `meters`, `ft`, `feet`, apostrophe foot units; reject ambiguous strings, invalid/negative/zero values, values above the 1,000 m screening ceiling and floor counts above 250. This is validation for screening, not evidence of truth. Nonstandard `building:height` is retained in the raw source, not silently treated as equivalent to `height`.

## Overture Maps buildings

- [Official acquisition documentation](https://docs.overturemaps.org/getting-data/), [building schema](https://docs.overturemaps.org/schema/reference/buildings/building/), [licensing and attribution](https://docs.overturemaps.org/attribution/).
- Acquisition: official `overturemaps` Python CLI 2.1.1, JLT bbox `55.1296,25.0607,55.1534,25.0823`. Release **2026-11-18.0** is recorded in the downloaded `.state` file. Actual sample: 1,220 building features. The client reads cloud GeoParquet; the local export is GeoJSON EPSG:4326.
- Fields inspected include height, num_floors, min_height, has_parts, level, sources, geometry and version. Building-part features were not separately downloaded: Overture offered insufficient height improvement to justify expanding this branch. Marina and Business Bay were not downloaded from Overture; this is an explicitly untested part of its local coverage.
- Attribution: **© OpenStreetMap contributors, Overture Maps Foundation**, plus applicable source-specific credit identified in `sources`. The official Buildings licensing section and each source's licence govern use; the export is not assumed to be public domain. Preserve source records rather than assuming Overture is independent of OSM.
- Matching: intersecting footprints with IoU ≥ 0.5; one-to-many cases and conflicts over 5 m flagged. No maximum-height selection or automatic OSM overwrite. `outputs/reports/overture.json` retains matches and source fields. Three potential fills across the extraction do not establish three safe independent measurements.

## GlobalBuildingAtlas — official split release

- [Official repository](https://github.com/zhu-xlab/GlobalBuildingAtlas), [GBA.LoD1](https://huggingface.co/datasets/zhu-xlab/GBA.LoD1), [GBA.ODbLPolygon](https://huggingface.co/datasets/zhu-xlab/GBA.ODbLPolygon), [published paper](https://essd.copernicus.org/articles/17/6647/2025/).
- The brief's older `vitrobot/GBA.LoD1` reference was superseded by the official repository's current instructions. Official representative `lod1.geojson` was downloaded, intersected with Dubai and identified **`africa/e055_n30_e060_n25`**. The folder label really is `africa`; it is not a claim that Dubai is geographically in Africa. Tile naming is a 5° × 5° WGS84 index.
- Downloaded files: `LoD1/africa/e055_n30_e060_n25.json` (96,530,814 bytes), `africa/e055_n30_e060_n25.geojson` from GBA.ODbLPolygon (331,130,704 bytes), `Polygon/africa/e055_n30_e060_n25.geojson` (220,428,876 bytes). Sizes were checked using the public Hugging Face tree API before download. Download time is in request diagnostics.
- Version: `main` snapshot acquired on the audit date; tree metadata records Git/LFS object hashes, and the raw manifest hashes the downloaded content. No immutable release tag was advertised for this sample.
- Schema verified in actual files: geometry Polygon, source/id/region in EPSG:3857 polygons; LoD1 JSON is a key-value mapping to `height` and `var`. Join key is source + id + region, exactly as the official `produce_lod1.py` describes. Geometry is then transformed to EPSG:32640 for metric analysis. Heights were joined directly, not inferred from 3D Z coordinates.
- Extraction: GDAL bbox crop of local files; no supported remote bbox extract was established. The official viewer explicitly prohibits automated WFS extraction, so it was not used. Both polygon components were tested; this Dubai sample's intersecting polygons came from the ODbL component; the separate non-ODbL polygon component returned zero rows in all three rectangles.
- Full GBA height presence is not accuracy: use `gba.json` and `*_gba_matches.csv` for local completeness and disagreement. OSM comparisons are consistency checks against another imperfect source, not validation against surveyed tower heights. Different acquisition epochs, roof definitions and parent/part geometry can explain part of the disagreement. No calibrated confidence interval is claimed from `var`.
- Licence: the official split release states **GBA.ODbLPolygon: ODbL**, **GBA.LoD1 and GBA.Polygon: CC BY-NC 4.0**, **GBA.Height: CC BY-NC 4.0**. This audit used LoD1 predicted heights with ODbL footprints; it did not use GBA.Height rasters. Credit **Zhu, Chen, Zhang, Shi and Wang (2025), GlobalBuildingAtlas, ESSD 17, 6647–6668, doi:10.5194/essd-17-6647-2025**, preserve attribution and noncommercial restrictions. A noncommercial educational analysis fits the intended use; do not infer unrestricted commercial reuse or unrestricted distribution of a mixed derived database. The project's own warning says combinations may create licence implications. Keep mixed processed databases local pending a distribution decision; do not relicense them as MIT just because audit code is yours.

## Dubai Municipality / Dubai Pulse

- [Municipality open data](https://www.dm.gov.ae/open-data2/) downloaded successfully and explicitly linked building permits, building usages and [building floor-level information](https://www.dubaipulse.gov.ae/data/dm-registration/dm_building_floor_level_information-open).
- Tested the floor page, a candidate building-information page, and public CKAN-style package search/show endpoints. The floor link came from the Municipality page; the building-information and CKAN URLs were exploratory candidates, not verified current API documentation.
- Actual result: several HTTP 200 responses contained the generic **Home – Data Dubai** HTML rather than records or JSON; one package-show request disconnected. No building-level geometry/height/floor records, usable file size or applicable dataset licence could be verified. Authentication requirements are not established by these results. Do not say the platform has no data, or that access is necessarily unrestricted or necessarily authenticated.
- No government data was merged; no access control was bypassed. Government data is not a dependency for the proposed prototype.

## Solar calculations and software

- [Astral 3.2 documentation](https://astral.readthedocs.io/en/latest/) provides astronomical position calculations. Input dates use **Asia/Dubai (UTC+4)**. Astral is Apache-2.0; OSMnx and NetworkX are BSD/MIT-family permissively licensed libraries as recorded in their installed package metadata; consult `dependency_licenses.json` for exact package metadata. Shapely, GeoPandas, pyproj, pandas, NumPy, Matplotlib and pytest were installed; `requirements.txt` pins the actual versions.
- CRS: EPSG:4326 inputs, EPSG:32640 UTM 40N for distances, EPSG:3857 only for source GBA crop, EPSG:4326 GeoJSON delivery. Never calculate metre distances directly in geographic degrees or Web Mercator.
- Walking speed: constant **1.3 m/s**, a modelling assumption. No calibrated pedestrian speed or thermal comfort model was fitted.

## Out-of-scope archived probe

Before the user's sunlight-only clarification, two small Open-Meteo requests returned JSON. Raw responses and a script remain for traceability; no environmental feature or environmental feasibility claim is part of the current recommendation. Do not use these regional values as street-level conditions. There is no wind, dust, sandstorm or medical prediction implementation.


## Open-Meteo optional header forecast

Added at owner request on1December2026. [Forecast API](https://open-meteo.com/en/docs) supplies current cloud_cover/is_day and daily uv_index_max at a fixed Business Bay reference point. These are modelled forecasts, not field observations. The UI derives simple sky labels from cloud-cover thresholds and displays UV as the daily forecast maximum. This source does not modify building geometry, shadow calculations or routing.

[Open-Meteo data licence](https://open-meteo.com/en/licence): CC BY4.0 attribution, with source link displayed beside the badge. API access/use terms remain separate from the data licence. No API credential is used for the present educational prototype.
