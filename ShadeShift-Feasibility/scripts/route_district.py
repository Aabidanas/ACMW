"""Build-stage CLI: arbitrary district access-point route and explicit uncertainty."""
import pathlib,sys,argparse,json
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shadeshift_data import DistrictRouter,RoutingError
p=argparse.ArgumentParser()
p.add_argument('--origin',type=float,nargs=2,metavar=('LON','LAT'),required=True)
p.add_argument('--destination',type=float,nargs=2,metavar=('LON','LAT'),required=True)
p.add_argument('--mode',choices=['screening','mapped_paths'],default='screening')
p.add_argument('--allow-boundary-halo',action='store_true');p.add_argument('--max-snap-m',type=float,default=35)
p.add_argument('--output',type=pathlib.Path)
a=p.parse_args()
try:
    result=DistrictRouter(ROOT/'data/processed/district',a.mode,a.allow_boundary_halo).route(a.origin,a.destination,a.max_snap_m)
    text=json.dumps(result,indent=2)
    if a.output:a.output.write_text(text,encoding='utf-8')
    else:print(text)
except RoutingError as e:
    print(json.dumps(dict(status='unsupported_request',reason=str(e))));sys.exit(2)
