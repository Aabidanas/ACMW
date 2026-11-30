# Mapped access availability — November 30, 2026

Building-centre selections often lie more than 35 m from a mapped path. The old fixed cutoff rejected these even when a nearby mapped route existed. A nearest edge could also belong to a disconnected component.

The runtime association limit is now 100 m. This is a bounded usability policy, not evidence of entrance access. The nearest eligible point remains preferred; up to six candidates within 25 m of its distance are tried, choosing the connected pair with the least combined off-network distance. No artificial edge is added. Exact same-access-point, directed topology, district boundary and no-path states remain enforced.

Associations crossing mapped water are rejected. Points on mapped water are accepted only within 3 m of an explicitly mapped bridge. This does not verify bridge elevation or sidewalk access. Selected points beyond 100 m can receive an explicit suggestion within 250 m; the app requires the user to select it. GPS accuracy remains limited to 35 m independently.

Access gaps are returned separately, with provenance and uncertainty retained. Gaps greater than 35 m or a non-nearest access selection trigger a prominent warning. Walking time, arrival and exposure cover the mapped route only; getting from a building to that route is unverified and excluded. Departure responses also preserve access fields. No building heights, graph connections, geographic assets or shadow calculations were changed.

## Executed comparison

`outputs/reports/endpoint_audit_inputs.json` contains 362 real named UI selections. `scripts/audit_endpoint_availability.py` checks these and 80 seeded directed origin–destination pairs, at least 100 m apart. Reports retain every selection and result; the original baseline was run before changing the router.

| Check | Before | After |
| --- | ---: | ---: |
| Eligible individual selections | 248/362 | 361/362 |
| Available mapped routes | 43/80 | 71/80 |
| Rejected for nearby-path cutoff in route batch | 36 | 0 |
| Disconnected routes in route batch | 1 | 9 |

The new disconnected count includes cases previously rejected before connectivity could be checked. The remaining individual rejection is on mapped water. The route batch took 16.5 seconds after the fix, excluding initialization and individual-selection checks. These counts measure graph access/connectivity, not field walkability, sunlight benefit, or district-wide success probability.

Remaining unsupported pairs in this sample: Ubora Residential Tower 2 → District Cooling Plant; Regalia By Deyaar → Polaris; Building 12 → B2B Tower; AG Tower → District Cooling Plant; J ONE → Azar Restaurant & Café; Tiara United Tower 2 → Regalia By Deyaar; Kamat Restaurant → Nobles Tower; Executive Tower C → UFC Gym; Azar Restaurant & Café → Aspect Tower. Their missing connections require source/access verification; widening the association indefinitely would hide that problem. This sample is not an exhaustive unsupported-area map.

## Validation

- 89 Python tests passed, including 36.3 m acceptance, excluded access distance, bounded suggestions, water crossing rejection, mapped bridge acceptance, isolated-edge fallback, existing one-way/disconnection constraints and structured HTTP errors. Synthetic fixtures are labelled as such.
- 17 frontend tests and the production build passed.
- Restarted local single-worker API. Live noon comparison, Trillionaire Residences → Opal Tower, now returns `no_improvement` rather than an access failure, with 41.4 m and 42.4 m unverified endpoint gaps. Recorded in `outputs/reports/access_http_check.json`; request took about 6.1 seconds including the coverage read. This does not establish a shade improvement.
- Detailed before/after reports: `outputs/reports/endpoint_availability_before.json` and `endpoint_availability_after.json`. Existing cached data was reused. No new downloads or field verification.

Local source/build changes are not yet committed or pushed. Previously recorded 35 m limits in historical reports/data metadata are superseded by the runtime policy above.
