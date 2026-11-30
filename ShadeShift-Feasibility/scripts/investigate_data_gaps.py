"""Rank unresolved-building influence and inspect cached pedestrian structures; no data edits."""
import collections
import functools
import json
import math
from pathlib import Path
import sqlite3
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import geopandas as gpd
import networkx as nx
import numpy as np
import shapely
from shapely.geometry import shape, LineString
from shadeshift_data.routing_engine import SunlightRouter
from scripts.model import write_json

D = ROOT / 'data/processed/district'
R = ROOT / 'outputs/reports'
engine = SunlightRouter(D)
result = engine.compare([55.2614374,25.1910917], [55.2668184,25.1927499], '2026-11-30T12:00:00+04:00', 120)
write_json(R / 'data_gap_reference_route.json', result)
state = engine.shadows.state(result['departure'])
buildings = engine.shadows.buildings
unknown = buildings[~buildings.shadow_model_supported.astype(bool)].copy()
tan = math.tan(math.radians(state['solar']['elevation_deg']))
unknown = unknown[unknown.distance(engine.shadows.region) <= engine.shadows.ceiling/tan]
bounds = unknown.bounds.to_numpy(); w,s,e,n = bounds.T
corners = np.stack([np.column_stack([w,s]),np.column_stack([w,n]),np.column_stack([e,n]),np.column_stack([e,s])],axis=1)
az = math.radians(state['solar']['azimuth_deg'])
offset = np.array([-engine.shadows.ceiling/tan*math.sin(az),-engine.shadows.ceiling/tan*math.cos(az)])
envelopes = shapely.convex_hull(shapely.multipoints(np.concatenate([corners,corners+offset],axis=1)))
rank = {}; profiles = []
for label, route in [('shortest',result['baseline']),('alternative',result['best_evaluated_candidate'])]:
    line = shapely.transform(shape(route['geometry']),engine.router.forward,interleaved=False)
    starts = np.arange(0,line.length,5.)
    weights = np.minimum(5.,line.length-starts)
    points = shapely.line_interpolate_point(line,starts+weights/2)
    in_shade = shapely.intersects(state['shade'],points)
    indices = np.flatnonzero(shapely.intersects(envelopes,line))
    covers = shapely.intersects(envelopes[indices,None],points[None,:]) & ~in_shade[None,:]
    count = covers.sum(axis=0)
    expected = shapely.intersects(state['unknown'],points) & ~in_shade
    assert np.array_equal(count>0,expected), 'Per-building sampling must reproduce the cached unknown envelope'
    profiles.append(dict(route=label,snapshot_unknown_m=float(weights[count>0].sum()),
                         maximum_simultaneous_unresolved_influences=int(count.max()),
                         contributing_features=int(np.any(covers,axis=1).sum())))
    for j, index in enumerate(indices):
        total = float(weights[covers[j]].sum())
        if not total: continue
        row = unknown.iloc[index]; key = row.building_id
        if key not in rank:
            centroid = gpd.GeoSeries([row.geometry.centroid],crs=buildings.crs).to_crs(4326).iloc[0]
            name = next((v for v in [row.name_en, row['name']] if isinstance(v,str) and v.strip()),None)
            rank[key] = dict(building_id=key, name=name, height_m=row.height_m,
                             height_source=row.height_source,shadow_role=row.shadow_role,
                             quality_flags=row.quality_flags,in_district=bool(row.in_district),
                             coordinate=[centroid.x,centroid.y],route_contributions=[])
        rank[key]['route_contributions'].append(dict(route=label,potential_influence_m=total,
            sole_unresolved_influence_m=float(weights[covers[j] & (count==1)].sum())))
ranked = list(rank.values())
for row in ranked:
    row['total_potential_m'] = sum(v['potential_influence_m'] for v in row['route_contributions'])
    row['total_sole_influence_m'] = sum(v['sole_unresolved_influence_m'] for v in row['route_contributions'])
ranked.sort(key=lambda x:(x['total_sole_influence_m'],x['total_potential_m']),reverse=True)
db = sqlite3.connect(ROOT/'data/raw/district_merge.sqlite')
@functools.lru_cache(maxsize=None)
def way(identifier):
    value = db.execute('SELECT xml FROM elements WHERE kind=? AND id=?',('way',identifier)).fetchone()
    element = ET.fromstring(value[0]); points=[]
    for node in element.findall('nd'):
        raw = db.execute('SELECT xml FROM elements WHERE kind=? AND id=?',('node',int(node.attrib['ref']))).fetchone()
        n = ET.fromstring(raw[0]); points.append((float(n.attrib['lon']),float(n.attrib['lat'])))
    return dict(tags={t.attrib['k']:t.attrib['v'] for t in element.findall('tag')}, points=points)
for row in ranked:
    tags = way(int(row['building_id'].split('/')[1]))['tags']
    row['cached_source_tags'] = tags
    row['name'] = row['name'] or tags.get('name:en') or tags.get('name')
structures=[]
for target in json.loads((D/'structure_review.json').read_text())['targets']:
    data=way(target['osm_way_id']); line=LineString(data['points'])
    projected=gpd.GeoSeries([line],crs=4326).to_crs(32640).iloc[0]
    structures.append(dict(osm_way_id=target['osm_way_id'],source_tags=data['tags'],
        start=data['points'][0],end=data['points'][-1],length_m=projected.length,
        affected_pair_indices=target['sampled_pair_indices']))
corridors = {}
old = json.loads((R/'sunlight_engine_scenarios.json').read_text())
for request in old:
    if request['departure'][11:13] != '12': continue
    G,a,z = engine.router.prepare(request['origin']['coordinate'],request['destination']['coordinate'])
    path = nx.shortest_path(G,a['node'],z['node'],weight='length')
    for u,v in zip(path,path[1:]):
        edge = min(G[u][v].values(),key=lambda e:e['length'])
        flags = engine._flags(edge)
        if 'road_centreline_sidewalk_alignment_unverified' not in flags: continue
        ids = edge['osmid'] if isinstance(edge['osmid'],list) else [edge['osmid']]
        for identifier in ids:
            identifier = int(identifier); source = way(identifier)
            line = shapely.transform(LineString(source['points']),engine.router.forward,interleaved=False)
            # Attribute only the actually traversed portion to each source way of a simplified edge.
            used = edge['geometry'].intersection(line.buffer(.10))
            if used.length < .01: continue
            row = corridors.setdefault(identifier,dict(osm_way_id=identifier,
                name=source['tags'].get('name:en') or source['tags'].get('name') or 'Unnamed',
                source_geometry_length_m=line.length,by_pair={}))
            row['by_pair'].setdefault(request['pair_index'],[]).append(used)
sidewalks=[]
for row in corridors.values():
    used_by_pair = {str(k):float(shapely.union_all(v).length) for k,v in row.pop('by_pair').items()}
    assert all(v <= row['source_geometry_length_m']+.5 for v in used_by_pair.values())
    sidewalks.append(dict(**row,actual_used_m_by_pair=used_by_pair,affected_pairs=len(used_by_pair),
                         total_traversed_m=sum(used_by_pair.values())))
sidewalks.sort(key=lambda x:x['total_traversed_m'],reverse=True)
db.close()
report=dict(reference_departure=result['departure'],comparison_status=result['status'],
    analysis='Static representative noon snapshot; five-metre midpoint samples, not time-dependent route exposure or predicted benefit from resolving a feature.',
    profiles=profiles,ranked_buildings=ranked,structures=structures,sidewalk_corridors_by_actual_usage=sidewalks,
    uncertainty_model='Declared 1000m ceiling potential-influence envelopes, not guessed actual heights or predicted shadows.',
    checks=['Per-feature sampled union equals cached unknown influence outside modelled shade',
            'Per-pair attributed sidewalk length does not exceed source-way length'],
    production_asset_changes=0, shadow_cache_stats=engine.shadows.stats)
write_json(R/'priority_data_gap_investigation.json',report)
print(json.dumps(dict(status=result['status'],profiles=profiles,top_buildings=ranked[:6],structures=structures),indent=2))
