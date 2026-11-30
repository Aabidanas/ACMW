"""Build stage 1: district-wide height provenance, graph assets, spatial QA and POIs."""
import os,pathlib,json,time,math,xml.etree.ElementTree as ET,collections
ROOT=pathlib.Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'outputs/.mplconfig'))
import geopandas as gpd,pandas as pd,numpy as np,networkx as nx,osmnx as ox
from shapely.geometry import Point,LineString,box
from shapely.ops import unary_union
from shapely import make_valid,normalize
from model import number,polygons,write_json
OUT=ROOT/'data/processed/district';REPORT=ROOT/'outputs/reports'
start=time.perf_counter();timings={}
boundary=gpd.read_file(OUT/'boundary.geojson').to_crs(32640).geometry.iloc[0]
region=gpd.read_file(OUT/'building_acquisition_region.geojson').to_crs(32640).geometry.iloc[0]
halo=boundary.buffer(250);halo_ll=gpd.GeoSeries([halo],crs=32640).to_crs(4326).iloc[0]
cache=OUT/'osm_buildings_base.gpkg'
if cache.exists():b=gpd.read_file(cache)
else:
    feats=ox.features_from_xml(ROOT/'data/raw/business_bay_district.osm',tags={'building':True,'building:part':True,'natural':'water'})
    feats=feats[feats.geometry.geom_type.isin(['Polygon','MultiPolygon'])].to_crs(32640)
    water=feats[feats.get('natural',pd.Series(index=feats.index,dtype=object)).eq('water')]
    if len(water):water[['geometry']].to_crs(4326).to_file(OUT/'water.geojson',driver='GeoJSON')
    b=feats[feats.get('building',pd.Series(index=feats.index,dtype=object)).notna()|feats.get('building:part',pd.Series(index=feats.index,dtype=object)).notna()].copy()
    b=b[b.intersects(region)].copy();b['building_id']=[f'{kind}/{identifier}' for kind,identifier in b.index]
    wanted=['building_id','name','name:en','building','building:part','height','building:levels','min_height','roof:height','access','geometry']
    b=b[[x for x in wanted if x in b]];b=b.rename(columns={'height':'raw_height','building:levels':'raw_levels','building:part':'raw_part','name:en':'name_en','min_height':'raw_min_height','roof:height':'raw_roof_height'})
    b['invalid_original']=~b.is_valid;b.geometry=b.geometry.map(lambda g:unary_union(polygons(g)))
    b=b[~b.is_empty].copy();b.to_file(cache,driver='GPKG')
timings['osm_buildings_read_s']=time.perf_counter()-start;print('OSM building rows',len(b),flush=True)
for column in ['raw_height','raw_levels','raw_part','raw_min_height','name','name_en','building','raw_roof_height']:
    if column not in b:b[column]=None
b['explicit_height_m']=b.raw_height.map(number);b['floor_count']=b.raw_levels.map(lambda x:number(x,'levels'))
b['height_m']=b.explicit_height_m.fillna(b.floor_count*3.2)
b['height_source']=np.where(b.explicit_height_m.notna(),'osm_explicit',np.where(b.floor_count.notna(),'osm_floor_estimate','unknown'))
b['height_is_estimated']=b.height_source.eq('osm_floor_estimate');b['source_dataset']='OpenStreetMap'
b['is_part']=b.raw_part.notna()&~b.raw_part.isin(['no','false'])
b['min_height_m']=b.raw_min_height.map(number).fillna(0)
b['duplicate_height_conflict']=False;b['duplicate_aliases']='[]'
b['geom_key']=b.geometry.map(lambda g:normalize(g).wkb_hex)
b['quality_rank']=b.height_source.map({'osm_explicit':0,'osm_floor_estimate':1,'unknown':2})
b=b.sort_values(['quality_rank','building_id']);duplicates=[];drop=[]
for key,group in b.groupby('geom_key',sort=False):
    if len(group)<2:continue
    keep=group.index[0];aliases=list(group.building_id);explicit=group.explicit_height_m.dropna()
    conflict=len(explicit)>1 and explicit.max()-explicit.min()>1
    duplicates.append(dict(ids=aliases,conflict=bool(conflict)))
    b.loc[keep,'duplicate_aliases']=json.dumps(aliases)
    if conflict:b.loc[keep,['height_m','height_source','height_is_estimated','duplicate_height_conflict']]=[None,'unknown',False,True]
    drop.extend(group.index[1:])
b=b.drop(index=drop).drop(columns=['geom_key','quality_rank']).reset_index(drop=True)
osm_base=b.copy()
gba_cache=OUT/'gba_crop.gpkg'
if gba_cache.exists():gba=gpd.read_file(gba_cache)
else:
    bounds=gpd.GeoSeries([region],crs=32640).to_crs(3857).total_bounds;frames=[]
    for component in ['odbl','polygon']:
        g=gpd.read_file(ROOT/'data/raw'/f'gba_dubai_{component}.geojson',bbox=tuple(bounds));assert g.crs.to_epsg()==3857
        g['component']=component;frames.append(g);print('GBA component',component,len(g),flush=True)
    gba=gpd.GeoDataFrame(pd.concat(frames,ignore_index=True),crs=3857).to_crs(32640);gba=gba[gba.intersects(region)].copy()
    gba['gba_key']=gba.source.astype(str)+gba.id.astype(str)+gba.region.astype(str)
    heights=json.loads((ROOT/'data/raw/gba_dubai_heights.json').read_bytes())
    gba['height_m']=gba.gba_key.map(lambda k:number(heights.get(k,{}).get('height')));gba['prediction_var']=gba.gba_key.map(lambda k:heights.get(k,{}).get('var'));del heights
    gba.geometry=gba.geometry.map(lambda g:unary_union(polygons(g)));gba=gba.drop_duplicates('gba_key');gba.to_file(gba_cache,driver='GPKG')
matches=[]
for i,row in b.iterrows():
    for j in gba.sindex.query(row.geometry,predicate='intersects'):
        g=gba.iloc[j];intersection=row.geometry.intersection(g.geometry).area
        if not intersection:continue
        iou=intersection/row.geometry.union(g.geometry).area
        if iou>=.5:matches.append(dict(osm_index=i,building_id=row.building_id,gba_key=g.gba_key,iou=iou,gba_height_m=g.height_m,osm_height_m=row.height_m,in_district=row.geometry.intersects(boundary)))
m=pd.DataFrame(matches);one=m.groupby('building_id').size();two=m.groupby('gba_key').size()
safe=m[m.building_id.map(one).eq(1)&m.gba_key.map(two).eq(1)&m.iou.ge(.7)&m.gba_height_m.notna()]
fills=safe[safe.osm_height_m.isna()];b['gba_key']=None;b['match_iou']=None
for row in fills.itertuples():
    i=row.osm_index
    if b.loc[i,'duplicate_height_conflict']:continue
    b.loc[i,['height_m','height_source','height_is_estimated','source_dataset','gba_key','match_iou']]=[row.gba_height_m,'global_building_atlas',True,'GBA.LoD1 + OSM footprint',row.gba_key,row.iou]
parts=b[b.is_part];parent_exclusions=[]
b['parent_parts_fraction']=0.;b['shadow_role']='extruded_footprint'
for i,row in b[~b.is_part].iterrows():
    intersect=parts.iloc[parts.sindex.query(row.geometry,predicate='intersects')]
    if not len(intersect):continue
    fraction=unary_union(list(intersect.geometry)).intersection(row.geometry).area/row.geometry.area
    b.loc[i,'parent_parts_fraction']=fraction
    if fraction>.5:b.loc[i,'shadow_role']='parent_outline_only';parent_exclusions.append(row.building_id)
b['shadow_model_supported']=b.height_m.notna()&b.min_height_m.lt(b.height_m)&b.shadow_role.ne('parent_outline_only')&~b.building.isin(['construction','proposed','ruins','demolished'])
b['in_district']=b.intersects(boundary)
def flags(row):
    result=['height_unverified_osm'] if row.height_source=='osm_explicit' else [row.height_source]
    if row.shadow_role=='parent_outline_only':result.append('parent_podium_remainder_unmodelled')
    if row.is_part and not number(row.raw_min_height):result.append('part_base_height_assumed_ground')
    if row.duplicate_height_conflict:result.append('duplicate_height_conflict')
    if pd.notna(row.raw_roof_height):result.append('roof_shape_simplified')
    return json.dumps(result)
b['quality_flags']=b.apply(flags,axis=1)
b.to_file(OUT/'buildings.gpkg',driver='GPKG');b.to_crs(4326).to_file(OUT/'buildings.geojson',driver='GeoJSON')
gba_core=gba[gba.intersects(boundary)]
unmatched=gba_core[~gba_core.gba_key.isin(m.gba_key)].copy()
unmatched['adoption_status']='diagnostic_only_not_merged';unmatched.to_crs(4326).to_file(OUT/'gba_unmatched_diagnostic.geojson',driver='GeoJSON')
m.to_csv(REPORT/'district_height_matches.csv',index=False)
timings['building_enrichment_s']=time.perf_counter()-start-timings['osm_buildings_read_s'];print('Enriched heights',b.height_source.value_counts().to_dict(),flush=True)
# Read source ways/nodes from SQLite merge instead of reparsing every acquisition file.
import sqlite3
db=sqlite3.connect(ROOT/'data/raw/district_merge.sqlite')
raw_nodes={};node_elements={};pois=[];restricted_nodes=set();barriers={}
for identifier,xml in db.execute("SELECT id,xml FROM elements WHERE kind='node'"):
    e=ET.fromstring(xml);lon=float(e.attrib['lon']);lat=float(e.attrib['lat'])
    raw_nodes[identifier]=(lon,lat);node_elements[identifier]=xml
    t={a.attrib['k']:a.attrib['v'] for a in e.findall('tag')}
    if t.get('foot') in ('no','private') or (t.get('access') in ('no','private','permit','customers') and t.get('foot') not in ('yes','designated','permissive')):restricted_nodes.add(identifier)
    if t.get('barrier'):barriers[identifier]=t
    if (t.get('name:en') or t.get('name')) and (t.get('highway')=='bus_stop' or t.get('railway') in ('station','subway_entrance') or t.get('shop')=='supermarket' or t.get('amenity') in ('cafe','restaurant')):
        point=Point(lon,lat)
        if gpd.GeoSeries([point],crs=4326).to_crs(32640).iloc[0].within(boundary):pois.append(dict(osm_id=identifier,name=t.get('name:en') or t.get('name'),kind=t.get('railway') or t.get('highway') or t.get('shop') or t.get('amenity'),lon=lon,lat=lat,level=t.get('level'),geometry=point))
kept_ways=[];used=set();directions={};rejected=collections.Counter();road_tags={}
for identifier,xml in db.execute("SELECT id,xml FROM elements WHERE kind='way'"):
    e=ET.fromstring(xml);t={a.attrib['k']:a.attrib['v'] for a in e.findall('tag')};h=t.get('highway')
    if not h:continue
    reason=None
    if h in ('motorway','motorway_link','trunk','trunk_link','construction','proposed','raceway','busway'):reason='prohibited_highway'
    elif t.get('foot') in ('no','private','use_sidepath'):reason='foot_restricted'
    elif t.get('access') in ('no','private','customers','permit','destination','delivery') and t.get('foot') not in ('yes','designated','permissive'):reason='access_restricted_or_destination_only'
    elif t.get('area')=='yes':reason='area_without_linear_route'
    elif h=='cycleway' and t.get('foot') not in ('yes','designated','permissive'):reason='cycleway_foot_permission_unestablished'
    if reason:rejected[reason]+=1;continue
    ids=[int(n.attrib['ref']) for n in e.findall('nd')]
    if len(ids)<2 or any(i not in raw_nodes for i in ids):rejected['incomplete_way']+=1;continue
    if not LineString([raw_nodes[i] for i in ids]).intersects(halo_ll):continue
    kept_ways.append(xml);used.update(ids);road_tags[identifier]=t
    if t.get('oneway:foot') in ('yes','1','true','-1') or t.get('foot:forward')=='no' or t.get('foot:backward')=='no':directions[identifier]=(t,set(zip(ids,ids[1:])))
db.close()
with (OUT/'walking_source.osm').open('wb') as stream:
    stream.write(b'<?xml version="1.0" encoding="UTF-8"?><osm version="0.6" generator="ShadeShift access-filtered district graph">')
    for identifier in sorted(used):stream.write(node_elements[identifier])
    for xml in kept_ways:stream.write(xml)
    stream.write(b'</osm>')
del node_elements,raw_nodes,kept_ways
tags=['sidewalk','sidewalk:left','sidewalk:right','foot','foot:forward','foot:backward','oneway:foot','access','bridge','tunnel','layer','level','covered','indoor','surface','crossing']
ox.settings.useful_tags_way=list(set(ox.settings.useful_tags_way+tags))
ox.settings.useful_tags_node=list(set(ox.settings.useful_tags_node+['barrier','crossing','entrance','access','foot','level','layer']))
G=ox.graph_from_xml(OUT/'walking_source.osm',bidirectional=True,simplify=False,retain_all=True)
G.remove_nodes_from([n for n in restricted_nodes if n in G]);direction_removed=0
for u,v,k,d in list(G.edges(keys=True,data=True)):
    if d['osmid'] not in directions:continue
    t,forward=directions[d['osmid']];fwd=(u,v) in forward;oneway=t.get('oneway:foot')
    if (oneway in ('yes','1','true') and not fwd) or (oneway=='-1' and fwd) or (t.get('foot:forward')=='no' and fwd) or (t.get('foot:backward')=='no' and not fwd):G.remove_edge(u,v,k);direction_removed+=1
G=ox.project_graph(G,to_crs=32640)
G=G.subgraph([n for n,d in G.nodes(data=True) if halo.covers(Point(d['x'],d['y']))]).copy()
G=ox.simplification.simplify_graph(G,node_attrs_include=['barrier','crossing','entrance'],edge_attrs_differ=tags,remove_rings=False)
for u,v,k,d in list(G.edges(keys=True,data=True)):
    line=d.get('geometry',LineString([(G.nodes[u]['x'],G.nodes[u]['y']),(G.nodes[v]['x'],G.nodes[v]['y'])]))
    if Point(line.coords[0]).distance(Point(G.nodes[u]['x'],G.nodes[u]['y']))>Point(line.coords[-1]).distance(Point(G.nodes[u]['x'],G.nodes[u]['y'])):line=LineString(list(line.coords)[::-1])
    if not halo.buffer(.1).covers(line):G.remove_edge(u,v,k);continue
    d['geometry']=line;d['length']=line.length;quality=[]
    h=d.get('highway');hset=set(h if isinstance(h,list) else [h]);mapped=hset.issubset({'footway','pedestrian','steps','path'})
    if not mapped:quality.append('road_centreline_sidewalk_alignment_unverified')
    if not d.get('sidewalk') and not mapped:quality.append('sidewalk_tag_missing')
    if not d.get('access') and not d.get('foot'):quality.append('public_access_not_explicit')
    if any(n in barriers for n in (u,v)):quality.append('barrier_access_check')
    def nonzero(value):
        values=value if isinstance(value,list) else [value]
        return any(x not in (None,'0',0,'no',False) for x in values)
    elevated=nonzero(d.get('bridge')) or nonzero(d.get('tunnel')) or nonzero(d.get('layer')) or nonzero(d.get('level')) or nonzero(d.get('indoor'))
    if elevated:quality.append('elevation_or_indoor_exposure_unmodelled')
    if nonzero(d.get('covered')):quality.append('covered_path_needs_separate_model')
    if 'steps' in hset:quality.append('stairs')
    d['quality_flags']=json.dumps(quality);d['pedestrian_geometry']=mapped;d['exposure_supported']=not elevated and not nonzero(d.get('covered'))
    d['outside_district_m']=line.difference(boundary).length
G.remove_nodes_from(list(nx.isolates(G)))
inside=G.edge_subgraph([(u,v,k) for u,v,k,d in G.edges(keys=True,data=True) if boundary.buffer(.05).covers(d['geometry'])]).copy()
mapped=inside.edge_subgraph([(u,v,k) for u,v,k,d in inside.edges(keys=True,data=True) if d['pedestrian_geometry']]).copy()
for graph,filename in [(G,'walking_halo.graphml'),(inside,'walking_inside.graphml'),(mapped,'walking_mapped_paths.graphml')]:ox.save_graphml(graph,OUT/filename)
nodes,edges=ox.graph_to_gdfs(inside)
edges.reset_index().to_crs(4326).to_file(OUT/'walking_edges.geojson',driver='GeoJSON')
nodes.reset_index().to_crs(4326).to_file(OUT/'walking_nodes.geojson',driver='GeoJSON')
if pois:gpd.GeoDataFrame(pois,crs=4326).to_file(OUT/'pois.geojson',driver='GeoJSON')
timings['total_s']=time.perf_counter()-start
def coverage(frame,poly):
    a=frame[frame.intersects(poly)];known=a.height_m.notna();areas=a.geometry.intersection(poly).area
    return dict(features=len(a),parents=int((~a.is_part).sum()),parts=int(a.is_part.sum()),explicit=int(a.height_source.eq('osm_explicit').sum()),floor_estimates=int(a.height_source.eq('osm_floor_estimate').sum()),gba_estimates=int(a.height_source.eq('global_building_atlas').sum()),unknown=int((~known).sum()),usable_pct=100*known.mean() if len(a) else None,feature_area_weighted_pct=100*areas[known].sum()/areas.sum() if areas.sum() else None)
def graphstats(graph):
    weak=sorted(nx.weakly_connected_components(graph),key=len,reverse=True);strong=sorted(nx.strongly_connected_components(graph),key=len,reverse=True)
    return dict(nodes=len(graph),directed_edges=graph.number_of_edges(),weak_components=len(weak),strong_components=len(strong),largest_weak_pct=100*len(weak[0])/len(graph) if weak else 0,largest_strong_pct=100*len(strong[0])/len(graph) if strong else 0)
summary=dict(boundary_area_km2=boundary.area/1e6,osm_core=coverage(osm_base,boundary),combined_core=coverage(b,boundary),combined_buffer=coverage(b,region),geometry_invalid_before=int(b.invalid_original.sum()),duplicate_groups=len(duplicates),duplicate_height_conflicts=sum(x['conflict'] for x in duplicates),parent_models_excluded=len(parent_exclusions),shadow_supported_core_features=int((b.shadow_model_supported&b.in_district).sum()),gba_crop_features=len(gba),gba_core_features=len(gba_core),gba_unmatched_diagnostic_features=len(unmatched),height_match_pairs=len(m),ambiguous_osm_matches=int((one>1).sum()),ambiguous_gba_matches=int((two>1).sum()),rejected_way_counts=dict(rejected),removed_pedestrian_direction_edges=direction_removed,network=dict(inside=graphstats(inside),halo=graphstats(G),mapped_paths=graphstats(mapped)),pois=len(pois),timings=timings)
write_json(REPORT/'district_build.json',summary)
write_json(OUT/'dataset.json',dict(name='ShadeShift Business Bay build data',version='2026-11-30',district_boundary='OSM relation 18471755, community 346',metric_crs='EPSG:32640',geographic_crs='EPSG:4326',walking_speed_m_s=1.3,min_supported_solar_elevation_deg=25,building_buffer_m=2200,height_ceiling_m=1000,default_max_snap_m=35,route_status='computational_not_field_verified',boundary_halo_m=250,sources=['OpenStreetMap ODbL','GlobalBuildingAtlas LoD1 CC BY-NC 4.0 predicted heights with ODbL polygons'],redistribution='Mixed derived data licence implications unresolved; local build assets, not unrestricted commercial data',summary=summary))
print(json.dumps(summary,indent=2),flush=True)
