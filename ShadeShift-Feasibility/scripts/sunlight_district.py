"""Run real district route comparison or bounded departure optimisation locally."""
import pathlib,sys,argparse,json
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shadeshift_data.routing_engine import SunlightRouter
from shadeshift_data.departure_optimizer import optimise_departure
from shadeshift_data.routing import RoutingError
from shadeshift_data.solar import SunlightError
p=argparse.ArgumentParser();sub=p.add_subparsers(dest='command',required=True)
for name in ['compare','depart']:
    c=sub.add_parser(name);c.add_argument('--origin',type=float,nargs=2,required=True,metavar=('LON','LAT'));c.add_argument('--destination',type=float,nargs=2,required=True,metavar=('LON','LAT'))
    c.add_argument('--max-detour-minutes',type=float,default=2);c.add_argument('--mode',choices=['screening','mapped_paths'],default='screening');c.add_argument('--output',type=pathlib.Path)
    if name=='compare':c.add_argument('--departure',required=True);c.add_argument('--arrive-by');c.add_argument('--height-scenario',choices=['central','lower','upper'],default='central')
    else:c.add_argument('--earliest',required=True);c.add_argument('--arrive-by',required=True);c.add_argument('--latest');c.add_argument('--max-wait-minutes',type=float,default=30);c.add_argument('--step-minutes',type=int,default=5)
a=p.parse_args()
try:
    engine=SunlightRouter(ROOT/'data/processed/district',a.mode)
    if a.command=='compare':result=engine.compare(a.origin,a.destination,a.departure,a.max_detour_minutes*60,a.arrive_by,a.height_scenario)
    else:result=optimise_departure(engine,a.origin,a.destination,a.earliest,a.arrive_by,a.latest,a.max_detour_minutes*60,a.max_wait_minutes*60,a.step_minutes*60)
    result['shadow_cache_stats']=engine.shadows.stats
    text=json.dumps(result,indent=2,allow_nan=False)
    if a.output:a.output.write_text(text,encoding='utf-8')
    else:print(text)
except (RoutingError,SunlightError) as e:
    print(json.dumps(dict(status='unsupported_request',code=getattr(e,'code','unsupported_route'),reason=str(e))));sys.exit(2)
