"""Build a source-preserving bridge/access and sidewalk review queue from cached real OSM."""
import pathlib,sys,json,sqlite3,xml.etree.ElementTree as ET,collections
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import geopandas as gpd,networkx as nx
from shapely.geometry import LineString
from scripts.model import write_json
from shadeshift_data.routing import DistrictRouter
OUT=ROOT/'data/processed/district';R=ROOT/'outputs/reports';router=DistrictRouter(OUT)
rows=json.loads((R/'sunlight_engine_scenarios.json').read_text(encoding='utf-8'));occurrences=collections.defaultdict(set);roads=collections.defaultdict(set)
for x in rows:
    if x['departure'][11:13]!='12':continue
    G,a,z=router.prepare(x['origin']['coordinate'],x['destination']['coordinate']);path=nx.shortest_path(G,a['node'],z['node'],weight='length')
    for u,v in zip(path,path[1:]):
        d=min(G[u][v].values(),key=lambda e:e['length']);ids=d.get('osmid',[]);ids=ids if isinstance(ids,list) else [ids]
        flags=d.get('quality_flags',[]);flags=json.loads(flags) if isinstance(flags,str) else flags
        for i in ids:
            if d.get('exposure_supported') not in (True,'True','true',1):occurrences[int(i)].add(x['pair_index'])
            if 'road_centreline_sidewalk_alignment_unverified' in flags:roads[int(i)].add(x['pair_index'])
db=sqlite3.connect(ROOT/'data/raw/district_merge.sqlite')
def source(identifier):
    value=db.execute('SELECT xml FROM elements WHERE kind=? AND id=?',('way',identifier)).fetchone()
    if not value:return None,None
    element=ET.fromstring(value[0]);tags={a.attrib['k']:a.attrib['v'] for a in element.findall('tag')};points=[]
    for node in element.findall('nd'):
        n=ET.fromstring(db.execute('SELECT xml FROM elements WHERE kind=? AND id=?',('node',int(node.attrib['ref']))).fetchone()[0]);points.append((float(n.attrib['lon']),float(n.attrib['lat'])))
    return tags,LineString(points)
targets=[];features=[]
for identifier,pairs in occurrences.items():
    tags,line=source(identifier);flags=[]
    if tags.get('bridge'):flags.append('bridge_deck_elevation_unknown')
    if tags.get('covered'):flags.append('covered_geometry_unverified')
    if tags.get('railway')=='platform' or tags.get('public_transport')=='platform':flags.append('station_platform_access_check')
    target=dict(osm_way_id=identifier,osm_url=f'https://www.openstreetmap.org/way/{identifier}',raw_tags=tags,sampled_pair_indices=sorted(pairs),verification_status='unverified',deck_elevation_m=None,review_flags=flags,required_evidence=['Public pedestrian access','Deck elevation relative to local flat ground, not layer or water clearance','Shelter/roof geometry or verified-open status'])
    targets.append(target);features.append(dict(osm_way_id=identifier,role='structure',review_flags=json.dumps(flags),sampled_pairs=len(pairs),geometry=line))
path=OUT/'structure_review.json';existing=json.loads(path.read_text()) if path.exists() else {}
write_json(path,dict(targets=targets,verified_overrides=existing.get('verified_overrides',[]),source='Cached live OSM snapshot, November 30 2026',research=dict(project_reference='https://www.rta.ae/wps/portal/rta/ae/home/news-and-media/AllProjects/ProjectDetails/dubai-water-canal?projid=Dubai-Water-Canal',design_reference='https://ae7.com/projects/suspension-bridge-at-dubai-water-canal/',finding='Public project/design material confirms crossings, but exact matched-segment deck elevations in the model ground datum were not established. Published 8.5m water clearance elsewhere is not adopted as a deck/ground height.',physical_structure_count='Three source bridge ways; two adjacent eastern segments may belong to the same crossing. No claim of three distinct physical bridges.')))
foot=router.edges[router.edges.pedestrian_geometry.isin([True,'True','true',1])]
queue=[]
for identifier,pairs in roads.items():
    tags,line=source(identifier)
    if line is None:continue
    projected=gpd.GeoSeries([line],crs=4326).to_crs(32640).iloc[0]
    near=foot.iloc[foot.sindex.query(projected.buffer(25),predicate='intersects')]
    nearby=set()
    for value in near.osmid:
        nearby.update(value if isinstance(value,list) else [value])
    queue.append(dict(osm_way_id=identifier,osm_url=f'https://www.openstreetmap.org/way/{identifier}',name=tags.get('name:en') or tags.get('name') or 'Unnamed',sampled_pairs=len(pairs),source_geometry_length_m=projected.length,sidewalk_tag=tags.get('sidewalk'),nearby_mapped_path_way_ids=sorted(nearby),verification_status='unverified',geometry=line))
queue.sort(key=lambda x:x['sampled_pairs']*x['source_geometry_length_m'],reverse=True);queue=queue[:12]
for index,item in enumerate(queue,1):item['priority']=index;features.append(dict(osm_way_id=item['osm_way_id'],role='sidewalk_alignment',review_flags='["requires_licensed_geometry_and_topology_verification"]',sampled_pairs=item['sampled_pairs'],geometry=item['geometry']))
gpd.GeoDataFrame(features,crs=4326).to_file(OUT/'verification_priority.geojson',driver='GeoJSON')
write_json(R/'sidewalk_review_queue.json',[{k:v for k,v in x.items() if k!='geometry'} for x in queue]);db.close()
print('Prepared',len(targets),'structure-way reviews and',len(queue),'sidewalk-corridor reviews; verified overrides:',len(existing.get('verified_overrides',[])))
