# ShadeShift

**The city changes. So should your route.**

A sunlight-focused walking-journey prototype for the full mapped Business Bay district, Dubai. It combines prepared geographic data, astronomical sun position, building-shadow geometry and constrained graph routing. Track: Smart Cities / Urban Mobility, Hack After Hours 2026.

## Start here

- [Master project/team context](CONTEXT.md): scope, three-person ownership, setup, API contracts and limitations.
- [Map interface](ShadeShift-Feasibility/MAP_INTERFACE.md): build/run instructions and checked behavior.
- [Backend API](ShadeShift-Feasibility/BACKEND_API.md): endpoints, requests and responses.
- [Teammate backend/data setup](ShadeShift-Feasibility/TEAM_BACKEND_SETUP.md): install the separate local data ZIP, verify it and test a fresh backend.
- [Current uncertainty evaluation](ShadeShift-Feasibility/PARTIAL_EXPOSURE.md).
- [Priority data-gap investigation](ShadeShift-Feasibility/DATA_GAP_INVESTIGATION.md): ranked building/podium, bridge/access and actual-used sidewalk review targets.
- [District data audit](ShadeShift-Feasibility/DISTRICT_DATA_REPORT.md) and [source attribution/licences](ShadeShift-Feasibility/DATA_SOURCES.md).

## Architecture and intelligence

React + Vite + Leaflet displays a local vector map. Python + FastAPI/Uvicorn exposes the engine. Astral computes solar position; Shapely/GeoPandas/pyproj compute geographic shadows and exposure; OSMnx/NetworkX load and search the walking graph. Data sources are OpenStreetMap and supplemental GlobalBuildingAtlas height estimates with preserved provenance. Exact dependencies are in `ShadeShift-Feasibility/requirements.txt` and `frontend/package-lock.json`.

The central data-analytics component evaluates sunlight as a walker progresses, compares candidate routes under a hard detour limit and searches bounded departure windows under arrival/waiting constraints. It uses no LLM, Google Maps API or live map tiles.

## Run locally

Use Python 3.12 and a Node version compatible with the locked Vite build. From `ShadeShift-Feasibility/`, create `.venv` and install `requirements.txt`; from `frontend/`, run `npm ci` and `npm run build`. Prepare the required local district assets before starting:

```powershell
& '.\.venv\Scripts\python.exe' -m uvicorn backend.app:app --host 127.0.0.1 --port 8000 --workers 1
```

The map is at the server root and interactive API documentation at `/docs`. Build the frontend before starting the server. Detailed portable setup and required asset filenames are in [CONTEXT.md](CONTEXT.md).

**The repository does not include the local raw/prepared geographic datasets, caches, virtual environment, `node_modules` or generated frontend build.** A clone needs a licence-appropriate prepared-data handoff or the documented acquisition/preparation workflow. Avoid repeating the large existing downloads unnecessarily.

## Evidence and limits

Recorded checks: **74 Python tests, six frontend Node tests and the production build passed**, with additional real HTTP and background-browser checks. See the linked reports and `outputs/reports/` for evidence. Run Python tests from `ShadeShift-Feasibility/` using `.venv/Scripts/python.exe -m pytest tests -q`; run `npm test` in `frontend/`.

The 27-case real-data replay returns 20 uncertain trade-offs, two partial-exposure shortest fallbacks and five no-improvements. All 15 formerly unavailable cases return partial results. **None establishes a positive sunlight reduction through separated conditional bounds.** These are computational checks, not field accuracy validation. Height, bridge, sidewalk alignment, access and entrance uncertainty remain; unknown sections and null recommendations are preserved. This is not verified turn-by-turn navigation or medical safety guidance.

Scope is sunlight only. Weather, wind, dust and sandstorm features are deferred. No public app deployment, final pitch PDF or organiser submission is claimed.

## Team and submission

The owner reports a three-person group. Actual member names/final assignments remain to be recorded; [CONTEXT.md](CONTEXT.md) proposes backend/integration, frontend and QA/pitch ownership. Do not invent contributions. The supplied guide requires a `hah26-teamname` repository and a root `/pitch` PDF; the current owner-selected repository is `ACMW`, so naming/submission requirements still need resolution. Deadline supplied by the owner: December 1, 2026, 08:00 UAE.

Dataset/library licences do not automatically license original project code. No open-source code licence has been selected in this handoff.
