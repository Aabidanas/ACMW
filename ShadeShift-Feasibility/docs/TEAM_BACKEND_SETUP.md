# Backend data handoff for Participant 2

GitHub contains the code, but the backend also needs prepared Business Bay buildings, paths and boundary files. Those local data files were deliberately excluded from the public repository. The separate data ZIP supplies them without copying the virtual environment, large original downloads or frontend dependencies. It does not change the model or create verified heights/access.

## What Participant 1 provides separately

1. `business-bay-2026-11-30.zip` — approximately 5.1 MB.
2. `business-bay-2026-11-30.zip.sha256` — archive checksum.

Both are generated in `ShadeShift-Feasibility/handoff/`. Keep that directory and its archive out of the public repository. The original OSM/GBA licence restrictions remain; `NOTICES.txt` in the archive preserves attribution and the unresolved mixed-data redistribution notice. This workflow prepares local files; it does not send/upload them or grant unrestricted redistribution rights.

The ZIP contains seven required prepared assets, the existing structure-review file, attribution notices and 16 already computed central noon shadow-cache files. Every payload file has a recorded byte size and SHA-256 checksum. The receiver verifies file integrity before installation. SHA-256 detects a damaged/inconsistent copy; it is not a signature proving who supplied it.

## Participant 2: install and run on Windows

Obtain the code from `https://github.com/Aabidanas/hah26-LaunchPad` and the two handoff files from Participant 1. Use the latest source version containing `scripts/handoff_data.py`. Install Python 3.12 if absent. Open PowerShell in the repository's `ShadeShift-Feasibility/` folder.

Create your own environment once:

```powershell
py -3.12 -m venv .venv
& '.\.venv\Scripts\python.exe' -m pip install -r requirements.txt
```

Replace the example ZIP path below with the location where you saved it. Keep the `.sha256` file beside the ZIP, with its original filename.

```powershell
& '.\.venv\Scripts\python.exe' scripts/handoff_data.py verify 'C:\path\to\business-bay-2026-11-30.zip'
& '.\.venv\Scripts\python.exe' scripts/handoff_data.py install 'C:\path\to\business-bay-2026-11-30.zip'
& '.\.venv\Scripts\python.exe' scripts/handoff_data.py check
```

Default installation target is `data/processed/district/`. The installer refuses to overwrite an existing directory. If you already have a dataset, leave it in place and run `check`, or choose a fresh destination using `--data-dir`. Do not delete existing assets just to make the command pass. For a custom destination, set `SHADESHIFT_DATA_DIR` to that same absolute folder before starting the server.

`check` starts the actual app through an in-process HTTP test client, then verifies health, coverage, map context, buildings, noon shadows and a real route comparison. Expected dataset identity for this snapshot: `f50e9c97bd965e31b8a11302`. The route can remain `trade_off_uncertain`; that is an honest model result, not an installation failure. A missing Python dependency must be resolved by installing the repository requirements.

Start the backend:

```powershell
& '.\.venv\Scripts\python.exe' -m uvicorn backend.app:app --host 127.0.0.1 --port 8000 --workers 1
```

Check `http://127.0.0.1:8000/health` and `/docs`. Participant 2 can then run their frontend against their own local backend. The existing Vite setup proxies `/api` to port 8000. `127.0.0.1` always means the machine running the browser/server; it does not point to Participant 1's computer. This handoff does not expose a server on the network.

If using the repository's current frontend, install/build it separately as described in `MAP_INTERFACE.md`. A backend-only installation does not need a frontend build: `/health`, `/api/*` and `/docs` work independently; the root map page needs built assets.

## Participant 1: recreate the package

From `ShadeShift-Feasibility/`:

```powershell
& '.\.venv\Scripts\python.exe' scripts/handoff_data.py pack
```

The existing district is read, not modified. Existing archive names are not overwritten; use `--output handoff/another-name.zip` for a new package. `--no-demo-cache` omits the optional warm noon geometry for a smaller archive; other dates/times compute normally. Do not edit a package's data without rebuilding its checksums. Do not copy the approximately 648 MB original GBA downloads for this setup.

Commands fail with a concise `handoff_failed` reason and a nonzero exit code on missing assets, unsupported/corrupt archives or an existing install target. Installation checks required files, allowlisted archive members, sizes, hashes and dataset identity, and stages the copy before renaming it into the fresh target. It rejects traversal paths and does not extract arbitrary ZIP members.

## Ownership and limitations

Executed on the owner's machine: the ZIP verified and installed into a fresh isolated directory; the installed copy passed health, coverage, map context, buildings, noon shadow and real route checks. It loaded 957 building features with dataset identity `f50e9c97bd965e31b8a11302`; the route remained `trade_off_uncertain` with zero established positive reduction under conditional bounds. The full Python suite passed **83 tests**, including nine archive/transport cases. Reports: `outputs/reports/handoff_all_tests.xml`, `handoff_tests.xml`, `handoff_smoke_check.json`. This is a successful clean-directory simulation on the owner's machine; the teammate's separate machine still needs to run the same check.

Participant 1 owns data/API/engine changes; Participant 2 owns `frontend/`. Use `BACKEND_API.md` for the shared contract. Preserve metre/second units, lon/lat order, offset-aware timestamps and unknown/null recommendation semantics. Do not add mock successful routes to hide unavailable paths.

This snapshot retains the same 2.2 km building buffer, daylight elevation limit of 25°, height provenance, unknown bridge/covered sections, access uncertainty and unverified sidewalk positions. Optional cache files are actual calculated geometries, not hardcoded route answers. No new data acquisition or field verification occurs during installation.
