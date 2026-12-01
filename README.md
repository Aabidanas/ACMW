# ShadeShift · LaunchPad

**Beyond the shortest route**

Sunlight-aware walking routes for Business Bay, Dubai. Built for **Hack After Hours 2026 · Smart Cities / Urban Mobility** by **Aabid Anas and Jay Rana**.

[Pitch PDF](pitch/ShadeShift-LaunchPad-Pitch.pdf) · [Documentation](ShadeShift-Feasibility/docs/README.md) · [Backend API](ShadeShift-Feasibility/docs/BACKEND_API.md) · [Project context](CONTEXT.md)

## Problem and solution

The shortest walk can expose someone to more direct sunlight. ShadeShift combines real building footprints, available heights and the changing sun position to compare walking routes and their estimated sunlight exposure. Choose endpoints, departure time and an acceptable detour on an interactive map.

The pilot covers the full mapped **6.57 km² Business Bay community 346**. It accepts arbitrary endpoints inside that boundary, subject to access and graph connectivity. Some journeys remain unsupported. Current scope is **sunlight, building shadows and pedestrian route/departure optimisation**. A small optional header badge shows today's UV/cloud-cover forecast. Weather-based routing, wind, dust and air quality remain deferred.

## Implemented features

- React/Leaflet map with named place/building selection and time-dependent predicted shadows. Night mode follows the calculated sun state, with a slate map, brighter routes and a moon indicator.
- Shortest walk versus an evaluated alternative, with walking times, estimated sunlight percentages and exposure bounds.
- Optional walk simulation with a smooth moving figure, timed exposure state and assumed-sun counter. The figure turns amber in modelled sunlight, green in shade and charcoal for unknown exposure or night.
- Hard detour constraints, unsupported/no-improvement states and bounded arrival/departure search in the backend.
- Cached district vectors; no Google Maps API, live map tiles, external geocoder or LLM is required for routing. The optional current-conditions badge uses Open-Meteo and needs internet.

The compact frontend compares routes at the selected departure time. The backend exposes arrival-deadline/waiting optimisation; detailed departure-plan results are not currently displayed in the results panel. The frontend's worth-the-detour rule is a preference heuristic, separate from the backend's uncertainty-aware recommendation.

## Architecture and data analytics

```text
React + Vite + Leaflet
        | local HTTP /api/*
FastAPI service (one worker, shared engine, busy-state handling)
        |
Solar position -> buffered building shadows -> timed route exposure
        |                         |
OSM walking graph -> constrained candidate search -> route/departure comparison
```

Astral predicts solar position. Shapely, GeoPandas and pyproj compute projected building shadows and geographic intersections. NetworkX/OSMnx support graph preparation and routing. The engine evaluates exposure as the walker progresses, comparing candidates within detour, waiting and arrival constraints. This is the central **data analytics** component. Physics and graph methods were chosen because geometry, solar position and schedules determine the prototype's objective; no trained ML model is used.

The shadow dataset extends **2.2 km beyond the district**, based on a 1,000 m height ceiling and supported solar elevation of at least 25°. Heights retain source provenance, including floor-derived and supplemental estimates. Missing heights remain unknown. Search is bounded and does not establish a globally optimal route.

## Run locally

Requires **Python 3.12**, Node.js 20.19+ or 22.12+ (Vite 7 requirement), and the prepared district dataset. From the repository root in PowerShell:

```powershell
cd ShadeShift-Feasibility
py -3.12 -m venv .venv
& '.\.venv\Scripts\python.exe' -m pip install -r requirements.txt
```

**Install data first.** Geographic files are deliberately Git-ignored. Obtain the existing licence-appropriate team bundle and its `.sha256` sidecar from Aabid; a plain clone does not contain them. Replace the ZIP path below with your saved copy:

```powershell
& '.\.venv\Scripts\python.exe' scripts/handoff_data.py verify 'C:\path\to\business-bay-2026-11-30.zip'
& '.\.venv\Scripts\python.exe' scripts/handoff_data.py install 'C:\path\to\business-bay-2026-11-30.zip'
& '.\.venv\Scripts\python.exe' scripts/handoff_data.py check
cd frontend
npm ci
npm run build
cd ..
& '.\.venv\Scripts\python.exe' -m uvicorn backend.app:app --host 127.0.0.1 --port 8000 --workers 1
```

Open [the app](http://127.0.0.1:8000), [API docs](http://127.0.0.1:8000/docs) or [health](http://127.0.0.1:8000/health). Existing installations can keep their environment/data; the installer refuses to overwrite an existing dataset. Use **one worker** because calculations share engine state. For frontend development, run `npm run dev` from `frontend/` with the API running.

See [team/data setup](ShadeShift-Feasibility/docs/TEAM_BACKEND_SETUP.md) for custom paths and integrity checks, or [data sources](ShadeShift-Feasibility/docs/DATA_SOURCES.md) and the existing acquisition scripts if a bundle is unavailable. Large downloads are not repeated automatically.

## Where everything lives

```text
README.md                       Project entry point and setup
CONTEXT.md                      Decisions, ownership and project history
PRODUCT.md / DESIGN.md          Product scope and visual direction
pitch/                         Final PDF, notes and editable build source
ShadeShift-Feasibility/
  backend/                     FastAPI endpoints and shared service
  shadeshift_data/              Solar, shadows, exposure and routing engine
  frontend/                    React map, UI, fonts and frontend tests
  scripts/                     Preparation, evaluation and data handoff
  tests/                       Python tests
  docs/                        API, setup, data and development guides
  outputs/reports/              Executed evaluation evidence
  data/                        Local geographic data (ignored)
  handoff/                     Local data ZIP and checksums (ignored)
```

Runtime folders retain existing paths so local environments and scripts continue working. Temporary review captures, rendering scratch files, dependencies and build outputs stay out of GitHub.

## Validation and limits

Latest executed checks: **99 Python tests, 30 frontend tests and the production build passed**. These verify implementation behavior, not field accuracy. From the application folder:

```powershell
& '.\.venv\Scripts\python.exe' -m pytest tests -q
cd frontend
npm test
npm run build
```

Real-data checks include nine candidate constraint/exposure invariants, unsupported low-sun and night states. The retained 27-case replay produced 20 uncertain trade-offs, two partial shortest fallbacks and five no-improvements; **none established a positive reduction through separated conditional bounds**. An access fix improved graph availability on the same 80 named-location pairs from 43 to 71; nine remained disconnected. Graph availability is not verified walkability.

The pitch example is an actual calculation at **30 November 2026, 12:00 UAE**: 13.46 to 13.92 minutes walking, and 8.35 to 4.10 minutes estimated sunlight (about 51% lower). Most estimated sunlight comes from unknown-height assumptions; bounds overlap and the backend recommendation is null. This is **not a measured or established shade improvement**. See [fresh real-data evidence](ShadeShift-Feasibility/outputs/reports/judge_audit_light_checks.json).

Road-centre-line geometry, entrances, bridge elevations and access remain unverified. No connector into a building or across water is invented. Daylight shadow routing below 25° solar elevation is unsupported; night is handled separately. Busy/cold calculations can require retrying. This is a planning prototype, not verified turn-by-turn navigation or medical safety guidance.

## Credits and licences

| Source / dependency | Use | Credit / licence |
|---|---|---|
| [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) | Boundary, buildings, streets, places | ODbL 1.0; attribution retained |
| [GlobalBuildingAtlas](https://github.com/zhu-xlab/GlobalBuildingAtlas), Zhu et al. (2025) | Supplemental estimated heights | GBA.LoD1 CC BY-NC 4.0; provenance retained |
| React, Vite, Leaflet, FastAPI, Uvicorn, Shapely | UI, map, API and geometry | MIT / BSD, as distributed |
| Astral, GeoPandas, pyproj, NetworkX, OSMnx | Solar and geographic/graph computation | Apache 2.0 / BSD / MIT, as distributed |
| Manrope and Newsreader | Local interface fonts | Included SIL Open Font Licence files |
| [Open-Meteo](https://open-meteo.com/) | Optional current sky / daily max UV forecast | CC BY 4.0; cloud-cover label derived locally |
| ReportLab | Reproducible pitch PDF | BSD; optional document-build dependency |

Full attribution and dataset restrictions: [DATA_SOURCES.md](ShadeShift-Feasibility/docs/DATA_SOURCES.md). Mixed-data redistribution/commercial-use rights remain unresolved; raw/prepared geographic databases and ZIPs are excluded. Exact source dependency versions are in `requirements.txt` and `frontend/package-lock.json`. No open-source licence for original project code has been selected; third-party licences do not automatically license it.

## Team

| Member | Responsibility |
|---|---|
| Aabid Anas | Backend, geographic data, routing engine and integration |
| Jay Rana | Frontend interface and map experience |

**LaunchPad** has two members; the owner reports organiser approval for this exception. Repository upload is separate from sharing the submission with organisers. No public app deployment or organiser submission is claimed.
