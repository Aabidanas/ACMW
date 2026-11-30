"""Reproducible graph-only routing audit using real named district selections."""
import argparse
import collections
import json
from pathlib import Path
import random
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from shapely.geometry import Point
from shadeshift_data.routing import DistrictRouter, RoutingError
from scripts.model import write_json

p=argparse.ArgumentParser();p.add_argument('--label',required=True);args=p.parse_args()
locations=json.loads((ROOT/'outputs/reports/endpoint_audit_inputs.json').read_text(encoding='utf-8'))
router=DistrictRouter(ROOT/'data/processed/district')
endpoints=[]
for loc in locations:
    row={k:loc[k] for k in ['id','name','coordinate']}
    try:
        access=router._snap(loc['coordinate'],getattr(router,'default_max_snap_m',35))
        row.update(status='available',off_network_distance_m=access['distance_m'])
    except RoutingError as e:row.update(status=e.code,reason=str(e))
    endpoints.append(row)
rng=random.Random(20261130);pairs=[];seen=set()
while len(pairs)<80:
    a,z=rng.sample(range(len(locations)),2)
    if (a,z) in seen:continue
    if Point(*router.forward(*locations[a]['coordinate'])).distance(Point(*router.forward(*locations[z]['coordinate'])))<100:continue
    seen.add((a,z));pairs.append((a,z))
routes=[];start=time.perf_counter()
for a,z in pairs:
    origin,dest=locations[a],locations[z]
    row=dict(origin=origin,destination=dest)
    try:
        r=router.route(origin['coordinate'],dest['coordinate'])
        row.update(status='available',distance_m=r['distance_m'],origin_access_point=r['origin_access_point'],destination_access_point=r['destination_access_point'])
    except RoutingError as e:row.update(status=e.code,reason=str(e))
    routes.append(row)
report=dict(label=args.label,selection='362 real named UI locations; 80 seeded OD pairs at least 100m apart; graph-only access/connectivity, not exposure or navigation validation',
    endpoint_outcomes=dict(collections.Counter(x['status'] for x in endpoints)),
    route_outcomes=dict(collections.Counter(x['status'] for x in routes)),endpoints=endpoints,routes=routes,runtime_s=time.perf_counter()-start)
write_json(ROOT/f'outputs/reports/endpoint_availability_{args.label}.json',report)
print(json.dumps({k:report[k] for k in ['label','endpoint_outcomes','route_outcomes','runtime_s']},indent=2))
