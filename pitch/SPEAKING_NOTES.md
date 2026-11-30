# Five-minute pitch

1. **0:00-0:35 - Problem.** Short walks can still involve substantial sunlight. Building shade moves throughout the day. Introduce the tagline.
2. **0:35-1:10 - Product.** Choose endpoints, time and acceptable detour. Make the time/exposure trade-off visible.
3. **1:10-2:30 - Live demo.** Use 30 November 2026 at noon UAE, origin lon/lat 55.2614374,25.1910917 and destination 55.2668184,25.1927499, with at most two extra minutes. Use one tab and warm the calculation beforehand. Move map time to show actual shadow changes. Wait for busy calculations rather than submitting parallel requests. Never present a saved answer as live.
4. **2:30-3:15 - Analytics.** Footprints + height provenance + sun position produce shadows, then exposure along candidate routes. Hard detour/arrival limits apply. Backend departure search works; the compact UI does not currently show its detailed schedule result. No trained ML model or global optimum is claimed.
5. **3:15-4:10 - Evidence.** 89 Python tests, 22 frontend tests and build passed. Example: about 51% lower estimated sunlight for about half a minute extra walking. Unknown-height assumptions dominate and bounds overlap: explicitly say this is not an established benefit. The backend recommendation is null. The earlier 27-case replay established no positive reduction through separated bounds.
6. **4:10-4:40 - Feasibility.** Full mapped 6.57 km² pilot. Missing entrances, sidewalks, bridges and heights limit reliability. Next: targeted verification, timing UX and broader evaluation.
7. **4:40-5:00 - Close.** Aabid Anas: backend/integration; Jay Rana: frontend. Vision: where and when to walk. Sunlight-only today.

Acknowledge existing shade-routing work if asked, including MIT Senseable City Lab's Cooling Path. Intended distinction: bounded detours, departure planning and explicit data uncertainty; do not claim the first shade-routing system.
