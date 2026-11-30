"""Audit downloaded OSM XML; all routing remains a computational screening result."""
import pathlib,json,time,math,xml.etree.ElementTree as ET,traceback,itertools
import osmnx as ox,geopandas as gpd,networkx as nx,pandas as pd,numpy as np
from shapely.geometry import Point,LineString
from shapely.ops import unary_union
from shapely import make_valid
from astral import Observer
from astral.sun import elevation,azimuth
import datetime
from zoneinfo import ZoneInfo
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from model import number,shadow,exposure,write_json
ROOT=pathlib.Path(__file__).resolve().parents[1]
ox.settings.useful_tags_way=list(set(ox.settings.useful_tags_way+['sidewalk','sidewalk:left','sidewalk:right','foot','access','bridge','tunnel','layer','level','covered','indoor','surface','crossing']))

def save(name,value):
    write_json(ROOT/'outputs/reports'/name,value)
def clean_walk_xml(path,out):
    root=ET.parse(path).getroot(); removed={}; kept=[]
    forbidden={'motorway','motorway_link','trunk','trunk_link','construction','proposed','raceway','busway'}
    for el in list(root):
        if el.tag=='relation': root.remove(el)
        if el.tag!='way': continue
        tags={t.attrib['k']:t.attrib['v'] for t in el.findall('tag')}
        reason=None
        if not tags.get('highway') or tags.get('highway') in forbidden: reason='not_walk_highway'
        elif tags.get('foot') in ('no','private') or (tags.get('access') in ('no','private','customers','permit') and tags.get('foot') not in ('yes','designated','permissive')): reason='access_restricted'
        elif tags.get('area')=='yes': reason='pedestrian_area_not_linear'
        elif tags.get('highway')=='cycleway' and tags.get('foot') not in ('yes','designated','permissive'): reason='cycleway_pedestrian_permission_unverified'
        if reason: root.remove(el); removed[reason]=removed.get(reason,0)+1
        else: kept.append(tags)
    ET.ElementTree(root).write(out,encoding='utf-8',xml_declaration=True)
    return removed,kept

def simple_graph(G):
    H=nx.DiGraph()
    for u,v,k,d in G.edges(keys=True,data=True):
        if not H.has_edge(u,v) or d['length']<H[u][v]['length']: H.add_edge(u,v,**d)
    return H

def path_edges(H,p): return [H[u][v] for u,v in zip(p,p[1:])]
def edge_ids(p): return {tuple(sorted((u,v))) for u,v in zip(p,p[1:])}
def overlap(H,p,q):
    shared=edge_ids(p)&edge_ids(q)
    def total(path,only=None): return sum(H[u][v]['length'] for u,v in zip(path,path[1:]) if only is None or tuple(sorted((u,v))) in only)
    return total(p,shared)/min(total(p),total(q))

def audit(name,area):
    start=time.perf_counter(); path=ROOT/'data/raw'/f'{name}.osm'
    b=ox.features_from_xml(path,tags={'building':True,'building:part':True})
    b=b[b.geometry.geom_type.isin(['Polygon','MultiPolygon'])].copy().to_crs(32640)
    b['building_id']=[f'{a}/{i}' for a,i in b.index]; cols=list(b.columns)
    invalid=int((~b.geometry.is_valid).sum()); duplicates=int(b.geometry.to_wkb().duplicated().sum())
    b.geometry=b.geometry.map(make_valid); b=b[b.geometry.geom_type.isin(['Polygon','MultiPolygon'])].copy()
    b=b.loc[~b.geometry.to_wkb().duplicated()].copy()
    b['explicit_height_m']=b.get('height',pd.Series(index=b.index,dtype=object)).map(number)
    # Nonstandard building:height is retained in raw data but not silently substituted.
    b['floor_count']=b.get('building:levels',pd.Series(index=b.index,dtype=object)).map(lambda x:number(x,'levels'))
    b['height_m']=b.explicit_height_m.fillna(b.floor_count*3.2)
    b['height_source']=np.where(b.explicit_height_m.notna(),'osm_explicit',np.where(b.floor_count.notna(),'osm_floor_estimate','unknown'))
    b['height_is_estimated']=b.height_source.eq('osm_floor_estimate'); b['source_dataset']='OpenStreetMap'
    b['data_quality_flag']=np.where(b.height_m.isna(),'missing_height','unverified_osm_attribute')
    lat,lon=area['center']; center=gpd.GeoSeries([Point(lon,lat)],crs=4326).to_crs(32640).iloc[0]
    study=center.buffer(600)
    core=b[b.intersects(study)]
    def coverage(z):
        usable=z.height_m.notna()
        return dict(buildings=len(z),explicit=int(z.explicit_height_m.notna().sum()),floor_count_available=int(z.floor_count.notna().sum()),floor_estimates=int(z.height_is_estimated.sum()),unknown=int((~usable).sum()),usable_pct=float(100*usable.mean()) if len(z) else None,area_weighted_pct=float(100*z[usable].geometry.area.sum()/z.geometry.area.sum()) if len(z) else None)
    maxh=float(b.height_m.max()) if b.height_m.notna().any() else None
    stats=dict(area=name,core=coverage(core),extraction=coverage(b),columns=cols,invalid_before=invalid,duplicate_geometries=duplicates,building_parts=int(b.get('building:part',pd.Series(dtype=object)).notna().sum()),polygon_count=int((b.geom_type=='Polygon').sum()),multipolygon_count=int((b.geom_type=='MultiPolygon').sum()),max_known_height_m=maxh,required_buffer_at_10deg_m=maxh/math.tan(math.radians(10)) if maxh else None,buffer_complete=False)
    # Preserve raw attributes in XML; GeoJSON contains normalised, auditable height fields.
    fields=['building_id','height_m','explicit_height_m','floor_count','height_source','height_is_estimated','source_dataset','data_quality_flag','geometry']
    b[fields].to_crs(4326).to_file(ROOT/'data/processed'/f'{name}_buildings.geojson',driver='GeoJSON')
    filtered=ROOT/'data/processed'/f'{name}_walking.osm'
    removed,ways=clean_walk_xml(path,filtered)
    G=ox.graph_from_xml(filtered,bidirectional=True,simplify=True,retain_all=True)
    G=ox.project_graph(G,to_crs=32640)
    G=G.subgraph([n for n,d in G.nodes(data=True) if study.covers(Point(d['x'],d['y']))]).copy()
    # Exclude simplified edges that leave the bounded study circle.
    for u,v,k,d in list(G.edges(keys=True,data=True)):
        if 'geometry' not in d: d['geometry']=LineString([(G.nodes[u]['x'],G.nodes[u]['y']),(G.nodes[v]['x'],G.nodes[v]['y'])])
        d['length']=d['geometry'].length
        if not study.buffer(.1).covers(d['geometry']): G.remove_edge(u,v,k)
    G.remove_nodes_from(list(nx.isolates(G)))
    components=sorted(nx.weakly_connected_components(G),key=len,reverse=True)
    nodes,edges=ox.graph_to_gdfs(G)
    ox.save_graphml(G,ROOT/'data/processed'/f'{name}_walking.graphml')
    edges[['geometry']].to_crs(4326).to_file(ROOT/'data/processed'/f'{name}_walking.geojson',driver='GeoJSON')
    H=simple_graph(G)
    stats['network']=dict(nodes=len(G),directed_edges=G.number_of_edges(),weak_components=len(components),largest_weak_pct=100*len(components[0])/len(G) if len(G) else 0,largest_strong_pct=100*len(max(nx.strongly_connected_components(G),key=len))/len(G) if len(G) else 0,excluded_ways=removed,edge_attribute_counts={tag:int(edges[tag].notna().sum()) if tag in edges else 0 for tag in ['sidewalk','foot','access','bridge','tunnel','layer','level','covered','indoor']},highway_counts=edges.highway.astype(str).value_counts().to_dict())
    # Three reproducible geographically separated ODs; not claimed as field-verified journeys.
    main=H.subgraph(components[0]); ns=list(main)
    ends=[min(ns,key=lambda n:G.nodes[n]['x']),max(ns,key=lambda n:G.nodes[n]['x']),min(ns,key=lambda n:G.nodes[n]['y']),max(ns,key=lambda n:G.nodes[n]['y'])]
    pairs=[(ends[0],ends[1]),(ends[2],ends[3]),(ends[0],ends[3])]
    routes=[]; route_union=[]; alternatives=[]
    for a,z in pairs:
        if a==z or not nx.has_path(main,a,z): continue
        candidates=list(itertools.islice(nx.shortest_simple_paths(main,a,z,weight='length'),8))
        base=candidates[0]; distinct=[base]
        for p in candidates[1:]:
            if all(overlap(H,p,q)<.8 for q in distinct): distinct.append(p)
        geo_nodes=nodes.to_crs(4326)
        alternatives.append(dict(origin=a,destination=z,origin_lonlat=list(geo_nodes.loc[a].geometry.coords)[0],destination_lonlat=list(geo_nodes.loc[z].geometry.coords)[0],candidate_count=len(candidates),distinct_below_80pct_overlap=len(distinct),baseline_m=sum(d['length'] for d in path_edges(H,base))))
        routes.append((a,z,candidates)); route_union.extend(d['geometry'] for d in path_edges(H,base))
    stats['od_pairs']=alternatives
    if route_union:
        corridor=unary_union(route_union)
        stats['near_baseline_100m']=coverage(b[b.distance(corridor)<=100])
        stats['potentially_influential_10deg']=coverage(b[b.distance(corridor)<=max(600,(maxh or 0)/math.tan(math.radians(10)))] )
    results=[]
    for hour in [9,12,15,17]:
        t=datetime.datetime(2026,11,30,hour,tzinfo=ZoneInfo('Asia/Dubai')); obs=Observer(lat,lon)
        el=elevation(obs,t); az=azimuth(obs,t)
        if el<10:
            results.append(dict(time=t.isoformat(),status='unsupported_low_elevation',elevation=el)); continue
        for factor in [1,.875,1.25]: # 2.8, 3.2, 4.0 metres/floor
            sstart=time.perf_counter()
            geoms=[shadow(r.geometry,r.height_m*(factor if r.height_is_estimated else 1),el,az) for r in b.itertuples() if pd.notna(r.height_m)]
            sh=unary_union(geoms)
            for u,v,d in H.edges(data=True):
                e=exposure(d['geometry'],sh); d.update(e); d['balanced']=e['walk_s']+e['sun_s']; d['sun_cost']=e['sun_s']+.001*e['walk_s']
            for a,z,initial in routes:
                cand=list(initial)
                for weight in ['sun_cost','balanced']:
                    cand.extend(itertools.islice(nx.shortest_simple_paths(H,a,z,weight=weight),4))
                unique={tuple(p):p for p in cand}.values()
                vals=[]
                for p in unique:
                    ds=path_edges(H,p); vals.append(dict(path=p,walk_s=sum(d['walk_s'] for d in ds),sun_s=sum(d['sun_s'] for d in ds),length_m=sum(d['length'] for d in ds)))
                base=min(vals,key=lambda x:x['walk_s']); feasible=[v for v in vals if v['walk_s']<=base['walk_s']+120+1e-6]
                best=min(feasible,key=lambda x:(x['sun_s'],x['walk_s'])); bal=min(feasible,key=lambda x:x['walk_s']+x['sun_s'])
                assert best['walk_s']<=base['walk_s']+120+1e-6
                results.append(dict(time=t.isoformat(),floor_m=3.2*factor,origin=a,destination=z,baseline=base,best_evaluated=best,balanced=bal,additional_walk_s=best['walk_s']-base['walk_s'],sun_reduction_s=base['sun_s']-best['sun_s'],sun_reduction_pct=100*(base['sun_s']-best['sun_s'])/base['sun_s'] if base['sun_s'] else None,overlap=overlap(H,base['path'],best['path']),candidate_count=len(vals),shadow_seconds=time.perf_counter()-sstart))
            if factor==1:
                fig,ax=plt.subplots(figsize=(10,10));
                for source,color in [('unknown','#dddddd'),('osm_floor_estimate','#e6a641'),('osm_explicit','#446f9c')]:
                    subset=b[b.height_source.eq(source)]
                    if len(subset): subset.plot(ax=ax,color=color,label=source)
                gpd.GeoSeries([sh],crs=32640).plot(ax=ax,color='#333333',alpha=.25)
                edges.plot(ax=ax,color='#63a78c',linewidth=.6)
                selected=[r for r in results if r.get('floor_m')==3.2 and r.get('time')==t.isoformat()]
                if selected:
                    for key,color in [('baseline','#ec4545'),('best_evaluated','#1755ef')]:
                        lines=[d['geometry'] for d in path_edges(H,selected[0][key]['path'])]
                        gpd.GeoSeries(lines,crs=32640).plot(ax=ax,color=color,linewidth=2,label=key)
                ax.set_xlim(center.x-650,center.x+650);ax.set_ylim(center.y-650,center.y+650)
                ax.set_title(f'{name} | {t:%Y-%m-%d %H:%M} UAE | predicted shadows\nBlue buildings: OSM height; ochre: floor estimate; grey: unknown\nRed route: shortest; blue: best evaluated | OSM contributors ODbL\nFlat ground; incomplete shadow buffer; paths NOT field verified',fontsize=10)
                ax.set_aspect('equal'); fig.savefig(ROOT/'outputs/maps'/f'{name}_{hour:02d}.png',dpi=140);plt.close(fig)
                gpd.GeoSeries([sh],crs=32640).to_crs(4326).to_file(ROOT/'data/processed'/f'{name}_shadow_{hour}.geojson',driver='GeoJSON')
    stats['runtime_s']=time.perf_counter()-start
    save(name+'_coverage.json',stats);save(name+'_routes.json',results)
    print(json.dumps(stats,default=str),flush=True)
    return stats

if __name__=='__main__':
    areas=json.loads((ROOT/'data/raw/study_areas.json').read_text()); output=[]
    for name,area in areas.items():
        try: output.append(audit(name,area))
        except Exception: 
            error=traceback.format_exc(); print(error,flush=True);save(name+'_error.json',dict(error=error))
    save('osm_summary.json',output)
