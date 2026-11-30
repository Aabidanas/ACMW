"""Identify real buildings/road sections behind the saved noon route comparison."""
import pathlib,os,json,math,xml.etree.ElementTree as ET
ROOT=pathlib.Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'outputs/.mplconfig'))
import geopandas as gpd,pandas as pd,osmnx as ox
from shapely.geometry import Point,LineString
from shapely.ops import unary_union
from shapely.affinity import translate
from model import shadow,number,write_json
from audit_osm import simple_graph,path_edges
from astral import Observer
from astral.sun import elevation,azimuth
import datetime
from zoneinfo import ZoneInfo
f=json.loads((ROOT/'outputs/reports/focused_proof.json').read_text(encoding='utf-8'))
r=next(x for x in f['results'] if x.get('hour')==12 and x.get('scenario')=='combined' and x.get('destination',{}).get('name')=='Choithrams')
G=ox.load_graphml(ROOT/'data/processed/business_bay_walking.graphml');H=simple_graph(G)
lines={key:[d['geometry'] for d in path_edges(H,r[key]['path'])] for key in ['baseline','best_evaluated']}
routes={k:unary_union(v) for k,v in lines.items()};both=unary_union(list(routes.values()))
b=gpd.read_file(ROOT/'data/processed/business_bay_combined.geojson').to_crs(32640)
raw=ET.parse(ROOT/'data/raw/business_bay_buffer.osm').getroot()
tags={f'{e.tag}/{e.attrib["id"]}':{t.attrib['k']:t.attrib['v'] for t in e.findall('tag')} for e in raw if e.tag in ('way','relation')}
exclude={x['id'] for x in f['excluded_parents']}
dt=datetime.datetime(2026,11,30,12,tzinfo=ZoneInfo('Asia/Dubai'));o=Observer(25.19,55.267);el=elevation(o,dt);az=azimuth(o,dt)
pieces={};contributors=[]
for row in b.itertuples():
    if pd.isna(row.height_m) or row.building_id in exclude:continue
    t=tags.get(row.building_id,{})
    mh=min(number(t.get('min_height')) or 0,row.height_m)
    sh=shadow(row.geometry,row.height_m-mh,el,az)
    if mh:
        length=mh/math.tan(math.radians(el));sh=translate(sh,-length*math.sin(math.radians(az)),-length*math.cos(math.radians(az)))
    pieces[row.building_id]=sh
    if sh.intersection(both).length>.01:
        name=t.get('name:en') or t.get('name')
        association=None
        if not name:
            matches=[]
            for other in b.iloc[b.sindex.query(row.geometry,predicate='intersects')].itertuples():
                ot=tags.get(other.building_id,{})
                if other.building_id==row.building_id or not (ot.get('name:en') or ot.get('name')):continue
                fraction=row.geometry.intersection(other.geometry).area/row.geometry.area
                if fraction>.5:matches.append((fraction,ot.get('name:en') or ot['name'],other.building_id))
            if matches:association=sorted(matches,reverse=True)[0][1]
        point=gpd.GeoSeries([row.geometry.representative_point()],crs=32640).to_crs(4326).iloc[0]
        contributors.append(dict(building_id=row.building_id,name=name or 'Unnamed mapped '+('building part' if 'building:part' in t else 'building'),spatial_parent_name=association,height_m=row.height_m,min_height_m=mh,height_source=row.height_source,floor_count=row.floor_count,osm_height_raw=t.get('height'),osm_levels_raw=t.get('building:levels'),building_part=t.get('building:part'),lon=point.x,lat=point.y,gross_baseline_shade_s=sum(x.intersection(sh).length for x in lines['baseline'])/1.3,gross_best_shade_s=sum(x.intersection(sh).length for x in lines['best_evaluated'])/1.3,osm_url='https://www.openstreetmap.org/'+row.building_id))
full=unary_union(list(pieces.values()))
replay={}
for key in lines:
    sun=sum(x.length-x.intersection(full).length for x in lines[key])/1.3
    replay[key]=dict(recalculated_sun_s=sun,saved_sun_s=r[key]['sun_s'],difference_s=sun-r[key]['sun_s'])
# Exclusive effects account for overlap by recomputing the union without each contributor.
for item in contributors:
    other=unary_union([s for identifier,s in pieces.items() if identifier!=item['building_id']])
    loss={k:sum(x.intersection(full).length-x.intersection(other).length for x in lines[k])/1.3 for k in lines}
    item['exclusive_baseline_shade_s']=loss['baseline'];item['exclusive_best_shade_s']=loss['best_evaluated']
    item['effect_on_sun_saving_s']=loss['best_evaluated']-loss['baseline']
contributors.sort(key=lambda x:abs(x['effect_on_sun_saving_s']),reverse=True)
for i,item in enumerate(contributors,1):item['label']=f'B{i}'
sections=[]
for key in lines:
    path=r[key]['path']
    for u,v in zip(path,path[1:]):
        d=H[u][v];ids=d.get('osmid',[]);ids=ids if isinstance(ids,list) else [ids]
        source=[tags.get('way/'+str(i),{}) for i in ids]
        highway=str(d.get('highway','unknown'));sidewalk=[t.get('sidewalk') for t in source if t.get('sidewalk')]
        foot=[t.get('foot') for t in source if t.get('foot')]
        point=d['geometry'].interpolate(.5,normalized=True)
        geo=gpd.GeoSeries([point],crs=32640).to_crs(4326).iloc[0]
        sections.append(dict(route=key,u=u,v=v,length_m=d['geometry'].length,highway=highway,name=str(d.get('name','Unnamed')),sidewalk=sidewalk,foot=foot,way_ids=ids,lon=geo.x,lat=geo.y,check='Confirm continuous public sidewalk and legal crossing; a road centre line is not a pedestrian survey' if 'footway' not in highway and 'pedestrian' not in highway else 'Confirm public access, crossing continuity and ground level'))
write_json(ROOT/'outputs/reports/verification_targets.json',dict(timestamp=dt.isoformat(),source='Local OSM/GBA snapshot; names are OSM labels, not independently verified',replay=replay,buildings=contributors,route_sections=sections,origin=r['origin'],destination=r['destination']))
print(json.dumps(dict(replay=replay,buildings=contributors),indent=2,default=str))
