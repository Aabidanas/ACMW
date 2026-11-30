"""Additional real ground-route checks; selection uses model eligibility, never observed benefit."""
import pathlib,sys,json,time
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import geopandas as gpd,networkx as nx
from shadeshift_data.routing_engine import SunlightRouter
from shadeshift_data.routing import RoutingError
from scripts.model import write_json
R=ROOT/'outputs/reports';engine=SunlightRouter(ROOT/'data/processed/district')
p=gpd.read_file(ROOT/'data/processed/district/pois.geojson').to_crs(32640)
p=p[p.level.isna()|p.level.astype(str).isin(['0','0.0'])]
origins=p[p.kind.isin(['bus_stop','subway_entrance','station'])].sort_values('lon')
selected=[];records=[];attempts=0
for _,a in origins.iterrows():
    if any(a.geometry.distance(x)<500 for x in selected):continue
    dest=p[(p.osm_id!=a.osm_id)&~p.kind.isin(['bus_stop','subway_entrance','station'])].copy();dest['separation_m']=dest.distance(a.geometry)
    dest=dest[(dest.separation_m>=250)&(dest.separation_m<=1200)].sort_values('separation_m')
    for _,z in dest.head(12).iterrows():
        attempts+=1
        try:
            G,x,y=engine.router.prepare([a.lon,a.lat],[z.lon,z.lat]);path=nx.shortest_path(G,x['node'],y['node'],weight='length');candidate=engine._candidate(G,path,'shortest')
            if any(d.get('exposure_supported') not in (True,'True','true',1) for d in candidate['steps']):continue
            result=engine.compare([a.lon,a.lat],[z.lon,z.lat],'2026-11-30T12:00:00+04:00',120)
            record=dict(origin=dict(name=a['name'],osm_id=int(a.osm_id),coordinate=[a.lon,a.lat]),destination=dict(name=z['name'],osm_id=int(z.osm_id),coordinate=[z.lon,z.lat]),status=result['status'],departure=result['departure'],candidate_count=result.get('candidate_count'),additional_walking_time_s=result.get('additional_walking_time_s'),modelled_sun_reduction_s=result.get('modelled_sun_reduction_s'),modelled_sun_reduction_pct=result.get('modelled_sun_reduction_pct'),runtime_s=result['runtime_s'],baseline=result['baseline'],recommendation=result.get('recommendation'))
            records.append(record);selected.append(a.geometry);print('Ground scenario',len(records),result['status'],flush=True);break
        except (RoutingError,nx.NetworkXNoPath,nx.NodeNotFound):continue
    if len(records)>=3:break
write_json(R/'sunlight_engine_ground_scenarios.json',dict(selection_policy='Up to three real transit-to-POI pairs 250–1200 m apart, spatially separated by 500 m; ordinary shortest route must be model-supported. No selection by sunlight improvement.',eligibility_attempts=attempts,scenarios=records))
