"""Business Bay named-access-point tests and part-aware static sensitivity audit."""
import json,pathlib,time,datetime,itertools,xml.etree.ElementTree as ET
import geopandas as gpd,pandas as pd,networkx as nx,osmnx as ox
from shapely.geometry import Point,LineString
from shapely.ops import unary_union
from shapely.affinity import translate
from zoneinfo import ZoneInfo
from astral import Observer
from astral.sun import elevation,azimuth
import math
from model import shadow,exposure,sunlight_runs,number,write_json
from audit_osm import simple_graph,path_edges,overlap
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=pathlib.Path(__file__).resolve().parents[1]; start=time.perf_counter()
G=ox.load_graphml(ROOT/'data/processed/business_bay_walking.graphml');H=simple_graph(G)
b=ox.features_from_xml(ROOT/'data/raw/business_bay_buffer.osm',tags={'building':True,'building:part':True})
b=b[b.geometry.geom_type.isin(['Polygon','MultiPolygon'])].to_crs(32640).copy()
b['building_id']=[f'{a}/{i}' for a,i in b.index]
b['height_m']=b.get('height',pd.Series(index=b.index,dtype=object)).map(number)
b['floor_count']=b.get('building:levels',pd.Series(index=b.index,dtype=object)).map(lambda x:number(x,'levels'))
b['height_source']=b.height_m.map(lambda x:'osm_explicit' if pd.notna(x) else 'unknown')
mask=b.height_m.isna()&b.floor_count.notna();b.loc[mask,'height_m']=b.loc[mask,'floor_count']*3.2;b.loc[mask,'height_source']='osm_floor_estimate'
c=gpd.read_file(ROOT/'data/processed/business_bay_combined.geojson').set_index('building_id')
for i,r in b.iterrows():
    if pd.isna(r.height_m) and r.building_id in c.index:
        q=c.loc[r.building_id]
        if pd.notna(q.height_m): b.loc[i,'height_m']=q.height_m;b.loc[i,'height_source']=q.height_source
b=b.loc[~b.geometry.to_wkb().duplicated()].copy()
b['is_part']=b.get('building:part',pd.Series(index=b.index,dtype=object)).notna()
b['min_height_m']=b.get('min_height',pd.Series(index=b.index,dtype=object)).map(number).fillna(0)
parts=b[b.is_part]; exclude=set(); parent_coverage=[]
for i,r in b[~b.is_part].iterrows():
    close=parts.iloc[parts.sindex.query(r.geometry,predicate='intersects')]
    if len(close):
        fraction=unary_union(list(close.geometry)).intersection(r.geometry).area/r.geometry.area
        if fraction>.5:
            exclude.add(r.building_id);parent_coverage.append(dict(id=r.building_id,name=str(r.get('name:en',r.get('name',''))),part_fraction=fraction,height_m=r.height_m))
b['part_parent_excluded']=b.building_id.isin(exclude)
nodes=gpd.GeoDataFrame([dict(node=n,geometry=Point(d['x'],d['y'])) for n,d in G.nodes(data=True)],crs=32640).set_index('node')
root=ET.parse(ROOT/'data/raw/business_bay.osm').getroot();rawnodes={int(n.attrib['id']):n for n in root.findall('node')}
restricted_nodes=set()
for identifier,n in rawnodes.items():
    tags={t.attrib['k']:t.attrib['v'] for t in n.findall('tag')}
    if tags.get('access') in ('no','private','customers','permit') or tags.get('foot') in ('no','private'):restricted_nodes.add(identifier)
bad_ways=set()
for w in root.findall('way'):
    tags={t.attrib['k']:t.attrib['v'] for t in w.findall('tag')}
    if any(int(n.attrib['ref']) in restricted_nodes for n in w.findall('nd')) or tags.get('oneway:foot') in ('yes','-1') or tags.get('foot:forward')=='no' or tags.get('foot:backward')=='no': bad_ways.add(int(w.attrib['id']))
removed_access_edges=0
for u,v,d in list(H.edges(data=True)):
    identifiers=d.get('osmid',[]); identifiers=identifiers if isinstance(identifiers,list) else [identifiers]
    if any(x in bad_ways for x in identifiers):H.remove_edge(u,v);removed_access_edges+=1
# Existing OSM bus-stop and shop POIs; evaluate graph access points only, never invent connectors.
poi_ids=[13950306651,2375973993,6513807819,6513845885]
pois=[]
for identifier in poi_ids:
    n=rawnodes[identifier];tags={t.attrib['k']:t.attrib['v'] for t in n.findall('tag')}
    pt=gpd.GeoSeries([Point(float(n.attrib['lon']),float(n.attrib['lat']))],crs=4326).to_crs(32640).iloc[0]
    d=nodes.distance(pt);node=int(d.idxmin())
    pois.append(dict(osm_node=identifier,name=tags.get('name:en',tags.get('name')),lon=float(n.attrib['lon']),lat=float(n.attrib['lat']),graph_node=node,snap_distance_m=float(d.min()),endpoint_status='requires_entrance_verification' if d.min()<=60 else 'over_60m_requires_entrance_mapping'))
pairs=[(pois[0],q) for q in pois[1:]]; reports=[]; caches={}
for hour in [9,12,15]:
    t=datetime.datetime(2026,11,30,hour,tzinfo=ZoneInfo('Asia/Dubai'));o=Observer(25.19,55.267);el=elevation(o,t);az=azimuth(o,t)
    for scenario in ['osm_only','combined','low','high','include_parent']:
        ss=time.perf_counter();pieces=[];contributors=[]
        for r in b.itertuples():
            if pd.isna(r.height_m) or (r.part_parent_excluded and scenario!='include_parent'): continue
            if scenario=='osm_only' and r.height_source=='global_building_atlas':continue
            h=r.height_m
            if r.height_source=='osm_floor_estimate': h=r.floor_count*({'low':2.8,'high':4.0}.get(scenario,3.2))
            if r.height_source=='global_building_atlas': h*=({'low':.8,'high':1.2}.get(scenario,1))
            mh=min(r.min_height_m,h)
            s=shadow(r.geometry,h-mh,el,az)
            if mh:
                length=mh/math.tan(math.radians(el));s=translate(s,-length*math.sin(math.radians(az)),-length*math.cos(math.radians(az)))
            pieces.append(s);contributors.append((r.building_id,s,r.height_source))
        shadows=unary_union(pieces);caches[hour,scenario]=shadows
        initial_shadows=unary_union([s for identifier,s,_ in contributors if identifier in c.index])
        for u,v,d in H.edges(data=True):
            line=d.get('geometry',LineString([(G.nodes[u]['x'],G.nodes[u]['y']),(G.nodes[v]['x'],G.nodes[v]['y'])]))
            # Ensure oriented polylines for longest continuous exposure calculation.
            if Point(line.coords[0]).distance(Point(G.nodes[u]['x'],G.nodes[u]['y']))>Point(line.coords[-1]).distance(Point(G.nodes[u]['x'],G.nodes[u]['y'])): line=LineString(list(line.coords)[::-1])
            d['geometry']=line;d.update(exposure(line,shadows));d['sun_cost']=d['sun_s']+.001*d['walk_s'];d['balanced']=d['walk_s']+d['sun_s']
        for origin,dest in pairs:
            a=origin['graph_node'];z=dest['graph_node']
            if not nx.has_path(H,a,z): reports.append(dict(hour=hour,scenario=scenario,origin=origin,destination=dest,status='no_directed_path'));continue
            candidates=[]
            for weight in ['length','sun_cost','balanced']:
                candidates.extend(itertools.islice(nx.shortest_simple_paths(H,a,z,weight=weight),12))
            vals=[]
            for p in {tuple(p):p for p in candidates}.values():
                ds=path_edges(H,p);vals.append(dict(path=p,length_m=sum(d['length'] for d in ds),walk_s=sum(d['walk_s'] for d in ds),sun_s=sum(d['sun_s'] for d in ds),shade_s=sum(d['walk_s']-d['sun_s'] for d in ds),longest_sun_s=sunlight_runs([d['geometry'] for d in ds],shadows)))
            base=min(vals,key=lambda x:x['walk_s']);feasible=[v for v in vals if v['walk_s']<=base['walk_s']+120+1e-6]
            best=min(feasible,key=lambda v:(v['sun_s'],v['walk_s']));balanced=min(feasible,key=lambda v:v['walk_s']+v['sun_s'])
            assert best['walk_s']<=base['walk_s']+120+1e-6
            corridor=unary_union([d['geometry'] for d in path_edges(H,best['path'])])
            near=b[b.distance(corridor)<=100];known=near.height_m.notna()
            distinct=[base]
            for v in vals:
                if all(overlap(H,v['path'],q['path'])<.8 for q in distinct):distinct.append(v)
            reports.append(dict(hour=hour,scenario=scenario,origin=origin,destination=dest,status='passed_computationally_not_field_verified',baseline=base,best_evaluated=best,balanced=balanced,additional_walk_s=best['walk_s']-base['walk_s'],sun_reduction_s=base['sun_s']-best['sun_s'],sun_reduction_pct=100*(base['sun_s']-best['sun_s'])/base['sun_s'] if base['sun_s'] else None,overlap=overlap(H,base['path'],best['path']),candidate_count=len(vals),distinct_candidate_count=len(distinct),near_route_buildings=len(near),near_route_usable_pct=float(100*known.mean()),near_route_area_weighted_pct=float(100*near[known].area.sum()/near.area.sum()),known_shadow_contributors=sum(s.intersects(corridor) for _,s,_ in contributors),initial_buffer_sun_s=sum(exposure(d['geometry'],initial_shadows)['sun_s'] for d in path_edges(H,best['path'])),elapsed_s=time.perf_counter()-ss))
        if scenario=='combined':
            fig,ax=plt.subplots(figsize=(10,10));
            for source,color in [('unknown','#dddddd'),('osm_floor_estimate','#e6a641'),('osm_explicit','#446f9c'),('global_building_atlas','#985ab7')]:
                subset=b[b.height_source.eq(source)]
                if len(subset):subset.plot(ax=ax,color=color)
            gpd.GeoSeries([shadows],crs=32640).plot(ax=ax,color='#222222',alpha=.22)
            gpd.GeoSeries([d['geometry'] for _,_,d in H.edges(data=True)],crs=32640).plot(ax=ax,color='#709b86',linewidth=.5)
            rr=[x for x in reports if x.get('scenario')==scenario and x.get('hour')==hour and 'baseline' in x][-1]
            for key,color in [('baseline','#e23e42'),('best_evaluated','#114fe0')]:gpd.GeoSeries([d['geometry'] for d in path_edges(H,rr[key]['path'])],crs=32640).plot(ax=ax,color=color,linewidth=2)
            for p in pois:
                pt=nodes.loc[p['graph_node']].geometry;ax.plot(pt.x,pt.y,'ko',ms=3);ax.annotate(p['name'],(pt.x,pt.y),fontsize=7)
            center=gpd.GeoSeries([Point(55.267,25.19)],crs=4326).to_crs(32640).iloc[0]
            ax.set_xlim(center.x-650,center.x+650);ax.set_ylim(center.y-650,center.y+650);ax.set_aspect('equal')
            ax.set_title(f'Business Bay | {hour:02d}:00 UAE | calculated shadows, flat-ground model\nBlue: OSM heights; gold: floors; purple: GBA prediction; grey: unknown\nRed: shortest graph path; blue: best evaluated (detour <= 120 s)\nNamed POI access points; entrance links and pedestrian access NOT verified\nOSM contributors ODbL; GBA Zhu et al. 2025 CC BY-NC 4.0',fontsize=9)
            fig.savefig(ROOT/'outputs/maps'/f'business_bay_focused_{hour:02d}.png',dpi=140);plt.close(fig)
            gpd.GeoSeries([shadows],crs=32640).to_crs(4326).to_file(ROOT/'data/processed'/f'business_bay_focused_shadow_{hour}.geojson',driver='GeoJSON')
out=dict(pois=pois,excluded_parents=parent_coverage,removed_access_edges=removed_access_edges,building_count=len(b),unknown_buildings=int(b.height_m.isna().sum()),runtime_s=time.perf_counter()-start,results=reports)
write_json(ROOT/'outputs/reports/focused_proof.json',out)
print(json.dumps({k:v for k,v in out.items() if k!='results'},default=str),flush=True)
