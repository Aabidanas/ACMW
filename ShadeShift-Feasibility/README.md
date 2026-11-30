# ShadeShift — sunlight data feasibility audit

**Fresh teammate setup:** [TEAM_BACKEND_SETUP.md](TEAM_BACKEND_SETUP.md) explains the separate local data archive, checksum verification, non-overwriting installer and actual backend smoke check.

**Map interface implemented:** see [MAP_INTERFACE.md](MAP_INTERFACE.md) for setup, features, tests and remaining limits. The React/Leaflet map uses real local API results, cached geographic context and explicit unknown exposure. Production build, 74 Python tests and six Node tests pass; real route/time/departure behavior was checked in a background browser. No public deployment was made.

**Current build stage:** the local backend API is implemented. Start with [BACKEND_API.md](BACKEND_API.md) for the server command, interactive documentation, endpoint contracts and real-data checks. **73 tests pass.** The sunlight engine supports partial exposure, conditional bounds and source-backed structure review; [PARTIAL_EXPOSURE.md](PARTIAL_EXPOSURE.md) records the 27-case replay, including 15 recovered partial results and no established positive reduction under separated bounds. [BUILD_STAGE_2.md](BUILD_STAGE_2.md) contains CLI commands; [ENGINE_EVALUATION.md](ENGINE_EVALUATION.md) is historical. Full Business Bay data preparation is in [DISTRICT_DATA_REPORT.md](DISTRICT_DATA_REPORT.md) and [BUILD_STAGE_1.md](BUILD_STAGE_1.md). The local map frontend is now implemented; see MAP_INTERFACE.md. Read root `CONTEXT.md` before changes; one human developer, sunlight-only scope.

This folder contains the executed audit, reusable geographic/sunlight engine, local backend API and working map interface. Scope: building geometry and heights, predicted sunlight/shade, pedestrian connectivity, exposure and constrained route/departure comparisons. No authentication, database or pitch has been built. The original audit below is retained as historical context.

Start with [FEASIBILITY_REPORT.md](FEASIBILITY_REPORT.md), [DATA_SOURCES.md](DATA_SOURCES.md) and [NEXT_STEPS.md](NEXT_STEPS.md). For the exact buildings and walking sections behind the noon example, see [VERIFICATION_TARGETS.md](VERIFICATION_TARGETS.md), including a labelled map and geographic 3D building extrusions. Numerical evidence is in `outputs/reports/`, request failures and run output in `outputs/logs/`, diagnostic maps in `outputs/maps/`. Inputs and processed geographic datasets remain local and are excluded from Git.

## Reproduce on this Windows machine

Run from this folder. Python 3.12.14 was found in the Codex runtime; it was absent from PATH. The environment is already installed locally.

```powershell
$auditPython = '.\.venv\Scripts\python.exe'
& $auditPython -m pytest tests -q --junitxml=outputs/reports/pytest.xml
& $auditPython scripts/test_solar.py
& $auditPython scripts/audit_osm.py
& $auditPython scripts/audit_overture.py
& $auditPython scripts/evaluate_gba.py
& $auditPython scripts/focused_proof.py
& $auditPython scripts/validate_outputs.py
& $auditPython scripts/build_report.py
```

To recreate the environment on this machine:

```powershell
& 'C:\Users\Other\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m venv .venv
& '.\.venv\Scripts\python.exe' -m pip install -r requirements.txt
```

On another machine use an installed Python 3.12 interpreter in place of the absolute runtime path. Dependency versions are pinned to those actually installed, including OSMnx 2.2.0, GeoPandas 1.2.0, Shapely 2.2.0 and Astral 3.2. Public services and future package availability may change.

## Acquire missing input files

These commands use public network endpoints and require network permission in a restricted environment. Existing acquisitions with matching recorded sizes are reused. Keep request logs with the dataset snapshot.

```powershell
& $auditPython scripts/download_osm.py
& $auditPython scripts/download_business_buffer.py
& $auditPython -m overturemaps download --bbox=55.1296,25.0607,55.1534,25.0823 -f geojson --type=building --connect_timeout=10 --request_timeout=30 -o data/raw/jlt_overture.geojson
& $auditPython scripts/audit_supplementary.py
& $auditPython scripts/audit_global_building_atlas.py
& $auditPython scripts/download_gba_tile.py
```

The GBA download is **648,090,394 bytes** across three files. Avoid re-downloading it unnecessarily. Its crop/enrichment takes several minutes on this environment. `probe_sources.py` is an optional bounded diagnostic for failed Overpass servers, not required to rerun the successful main-API workflow. The wider Business Bay XML is merged from four API requests because one larger request exceeded OSM's 50,000-node limit.

## Interpretation and limitations

Blue footprint maps use explicit OSM attributes; ochre indicates floor estimates; purple in focused maps indicates GBA predictions; grey means unresolved height. Shadows are flat-ground calculations. Footprint and part counts are not counts of unique occupied buildings. Broad screening maps intentionally expose missing data and incomplete buffers.

The named-POI proof compares graph access points near OSM POIs; it does not invent a path to their entrances. These are not verified pedestrian navigation instructions. The exposure measure is modelled unshaded walking duration, not observed radiation, temperature, thermal comfort or medical safety. No route is claimed globally shade-optimal.

The user narrowed scope to sunlight during the audit. Two small environmental API probes had already run; their archived scripts and logs are excluded from the product scope, development recommendation and sunlight feasibility verdict. No further environmental work is planned.

## Event and repository handoff

This audit is for the Smart Cities / Urban Mobility track described in the supplied brief. Core intelligence is astronomical prediction, geometry intersection, graph optimisation and uncertainty analysis. No chatbot or trained neural model is needed for this proof. Do not present shade routing itself as unprecedented.

The owner has authorised development and the local routing/sunlight engine is implemented. Project source is now uploaded to the owner-selected Aabidanas/ACMW repository; organiser submission and naming compliance remain outstanding. The registered team must confirm the event window with organisers, create one `hah26-teamname` repository, supply its real team members and responsibilities, add setup/testing/data licences to its README, and place its own pitch PDF under `/pitch`. Team identities were not supplied and have not been invented. Submission deadline supplied by the user: **December 1, 2026, 08:00 Asia/Dubai**.
