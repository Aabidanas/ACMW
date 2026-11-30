"""District route coverage, unsupported areas and diagnostic outputs for the build."""
import pathlib,sys,os,json,math,time,datetime
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'outputs/.mplconfig'))
import geopandas as gpd,pandas as pd,networkx as nx,osmnx as ox
from shapely.geometry import Point,box,LineString,shape
from shapely.ops import unary_union
from shapely import normalize,transform
from pyproj import Transformer
from model import write_json,shadow
from shadeshift_data import DistrictRouter,RoutingError
from astral import Observer
from astral.sun import elevation,azimuth
from zoneinfo import ZoneInfo
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
OUT=ROOT/'data/processed/district';R=ROOT/'outputs/reports';start=time.perf_counter()
router=DistrictRouter(OUT);strict=DistrictRouter(OUT,'mapped_paths');boundary=router.boundary
b=gpd.read_file(OUT/'buildings.gpkg');core=b[b.in_district.astype(bool)]
G=router.graph;nodes,edges=ox.graph_to_gdfs(G)
components=sorted(nx.weakly_connected_components(G),key=len,reverse=True);main=set(components[0])
physical=edges.copy();physical['geom_key']=physical.geometry.map(lambda g:normalize(g).wkb_hex);physical=physical.drop_duplicates('geom_key')
strict_edges=ox.graph_to_gdfs(strict.graph,nodes=False)
minx,miny,maxx,maxy=boundary.bounds;cells=[]
for x in range(math.floor(minx/500)*500,math.ceil(maxx/500)*500,500):
    for y in range(math.floor(miny/500)*500,math.ceil(maxy/500)*500,500):
        cell=box(x,y,x+500,y+500).intersection(boundary)
        if cell.area<1000:continue
        buildings=core.iloc[core.sindex.query(cell,predicate='intersects')]
        weights=buildings.geometry.intersection(cell).area;known=buildings.height_m.notna()
        route_edges=physical.iloc[physical.sindex.query(cell,predicate='intersects')];length=route_edges.intersection(cell).length.sum()
        foot_edges=strict_edges.iloc[strict_edges.sindex.query(cell,predicate='intersects')];foot_length=foot_edges.intersection(cell).length.sum()/2
        ns=nodes[nodes.intersects(cell)];main_pct=100*sum(n in main for n in ns.index)/len(ns) if len(ns) else 0
        area_pct=float(100*weights[known].sum()/weights.sum()) if weights.sum() else None
        reasons=[]
        if length<10:reasons.append('little_or_no_mapped_network')
        if main_pct<90:reasons.append('network_component_gaps')
        if area_pct is not None and area_pct<85:reasons.append('height_area_coverage_below_85pct')
        if length>0 and foot_length/length<.5:reasons.append('road_centreline_geometry_dominates')
        cells.append(dict(cell_id=f'{x}_{y}',geometry=cell,building_features=len(buildings),height_usable_pct=float(100*known.mean()) if len(buildings) else None,height_area_weighted_pct=area_pct,mapped_network_m=float(length),mapped_pedestrian_geometry_m=float(foot_length),main_component_nodes_pct=main_pct,data_gap_flags=json.dumps(reasons),data_gap=bool(reasons)))
grid=gpd.GeoDataFrame(cells,crs=32640);grid.to_crs(4326).to_file(OUT/'coverage_grid.geojson',driver='GeoJSON')
# Cross-district named place pairs, spread over the bounding area; no synthetic geographic points.
pois=gpd.read_file(OUT/'pois.geojson').to_crs(32640)
eligible=pois[pois.level.isna()|pois.level.astype(str).isin(['0','0.0'])].copy()
eligible['snap_m']=eligible.distance(unary_union(list(edges.geometry)))
eligible=eligible[eligible.snap_m<=35].copy();eligible=eligible.drop_duplicates(['name','kind'])
chosen=[]
for gx in range(3):
    for gy in range(3):
        region=box(minx+(maxx-minx)*gx/3,miny+(maxy-miny)*gy/3,minx+(maxx-minx)*(gx+1)/3,miny+(maxy-miny)*(gy+1)/3)
        subset=eligible[eligible.intersects(region)]
        if len(subset):chosen.append(subset.iloc[subset.distance(region.centroid).argmin()])
transit=eligible[eligible.kind.isin(['bus_stop','subway_entrance','station'])]
chosen.extend([r for _,r in transit.head(4).iterrows()]);chosen={int(p.osm_id):p for p in chosen}.values();chosen=list(chosen)
pairs=[]
for i,a in enumerate(chosen):
    for z in chosen[i+1:]:
        if a.geometry.distance(z.geometry)>=500:pairs.append((a,z))
pairs.sort(key=lambda pair:pair[0].geometry.distance(pair[1].geometry),reverse=True)
pairs=pairs[:18];route_results=[];route_features=[]
for a,z in pairs:
    request=dict(origin=dict(name=a['name'],osm_id=int(a.osm_id),coordinate=[a.lon,a.lat]),destination=dict(name=z['name'],osm_id=int(z.osm_id),coordinate=[z.lon,z.lat]))
    for mode,instance in [('screening',router),('mapped_paths',strict)]:
        try:
            result=instance.route([a.lon,a.lat],[z.lon,z.lat]);line=transform(shape(result['geometry']),instance.forward,interleaved=False)
            near=core[core.distance(line)<=100];known=near.height_m.notna()
            record=dict(**request,mode=mode,status='route_found',distance_m=result['distance_m'],walking_time_s=result['walking_time_s'],origin_snap_m=result['origin_access_point']['off_network_distance_m'],destination_snap_m=result['destination_access_point']['off_network_distance_m'],quality_flags=result['quality_flags'],exposure_supported=result['exposure_supported'],near_100m_features=len(near),near_100m_usable_pct=100*known.mean() if len(near) else None,near_100m_area_weighted_pct=100*near[known].area.sum()/near.area.sum() if len(near) else None,outside_district_m=result['outside_district_m'])
            route_results.append(record)
            if mode=='screening':route_features.append(dict(route_id=len(route_features),origin=a['name'],destination=z['name'],geometry=line))
        except RoutingError as e:route_results.append(dict(**request,mode=mode,status='unsupported',reason=str(e)))
    print('Evaluated POI',int(a.osm_id),'to',int(z.osm_id),flush=True)
# Regression OD from the original audit, now using the full district data and edge snapping.
try:
    regression=router.route([55.2614374,25.1910917],[55.2668184,25.1927499]);write_json(R/'district_example_route.json',regression)
except RoutingError as e:regression=dict(status='unsupported',reason=str(e));write_json(R/'district_example_route.json',regression)
routes=gpd.GeoDataFrame(route_features,crs=32640)
if len(routes):routes.to_crs(4326).to_file(OUT/'audit_routes.geojson',driver='GeoJSON')
when=datetime.datetime(2026,11,30,12,tzinfo=ZoneInfo('Asia/Dubai'));o=Observer(25.183,55.272);el=elevation(o,when);az=azimuth(o,when)
target=unary_union(list(routes.geometry)) if len(routes) else boundary
supported=b[b.shadow_model_supported.astype(bool)].copy();reach=supported.height_m/math.tan(math.radians(el))
supported=supported[supported.distance(target)<=reach].copy();contributors=[]
from shapely.affinity import translate
for row in supported.itertuples():
    mh=min(row.min_height_m,row.height_m);s=shadow(row.geometry,row.height_m-mh,el,az)
    if mh:
        d=mh/math.tan(math.radians(el));s=translate(s,-d*math.sin(math.radians(az)),-d*math.cos(math.radians(az)))
    if s.intersects(target):contributors.append(dict(building_id=row.building_id,height_source=row.height_source,height_m=row.height_m,geometry=s.intersection(boundary)))
shadow_union=unary_union([c['geometry'] for c in contributors])
if not shadow_union.is_empty:gpd.GeoSeries([shadow_union],crs=32640).to_crs(4326).to_file(OUT/'audit_route_shadows_noon.geojson',driver='GeoJSON')
for record in route_results:
    if record['status']!='route_found' or record['mode']!='screening':continue
    match=routes[(routes.origin==record['origin']['name'])&(routes.destination==record['destination']['name'])]
    if not len(match):continue
    line=match.geometry.iloc[0];record['known_noon_shadow_contributors']=sum(c['geometry'].intersects(line) for c in contributors)
    if record['exposure_supported']:
        shaded=line.intersection(shadow_union).length;record['static_noon_model_sun_s']=(line.length-shaded)/1.3
    else:record['static_noon_model_sun_s']=None
acq=json.loads((R/'district_acquisition.json').read_text());acquisition_region=gpd.read_file(OUT/'building_acquisition_region.geojson').to_crs(32640).geometry.iloc[0]
coverage=unary_union(list(gpd.GeoSeries([box(*x['bbox']).segmentize(.0005) for x in acq['successful_tiles']],crs=4326).to_crs(32640)))
uncovered=acquisition_region.difference(coverage).area
source_matches=pd.read_csv(R/'district_height_matches.csv');known=source_matches[source_matches.in_district&source_matches.osm_height_m.notna()&source_matches.gba_height_m.notna()]
high=known[known.osm_height_m>=100]
summary=dict(acquisition_uncovered_m2=uncovered,grid_cells=len(grid),cells_with_data_gaps=int(grid.data_gap.sum()),named_pairs_tested=len(pairs),routing_results=route_results,screening_routes_found=sum(x['status']=='route_found' and x['mode']=='screening' for x in route_results),mapped_path_routes_found=sum(x['status']=='route_found' and x['mode']=='mapped_paths' for x in route_results),core_highrise_osm_gba_pairs=len(high),core_highrise_median_gba_osm_ratio=float((high.gba_height_m/high.osm_height_m).median()) if len(high) else None,known_noon_contributors_to_test_routes=len(contributors),road_centreline_edge_pct=100*sum('road_centreline' in str(d.get('quality_flags')) for _,_,d in G.edges(data=True))/G.number_of_edges(),regression_example_status=regression['status'],runtime_s=time.perf_counter()-start)
write_json(R/'district_evaluation.json',summary)
fig,axs=plt.subplots(1,2,figsize=(16,8))
colors={'osm_explicit':'#386d9a','osm_floor_estimate':'#d9a03a','global_building_atlas':'#9765b3','unknown':'#c8c8c8'}
for source,color in colors.items():
    subset=core[core.height_source.eq(source)]
    if len(subset):subset.plot(ax=axs[0],color=color,linewidth=0)
gpd.GeoSeries([boundary],crs=32640).boundary.plot(ax=axs[0],color='#202d3b',linewidth=1.3)
axs[0].set_title('Full Business Bay: building height provenance\nOSM explicit / floor estimate / GBA prediction / unknown')
grid[grid.data_gap].plot(ax=axs[1],color='#f9e1d7',edgecolor='#aaaaaa',linewidth=.4)
if len(grid[~grid.data_gap]):grid[~grid.data_gap].plot(ax=axs[1],color='#dcebdc',edgecolor='#aaaaaa',linewidth=.4)
physical.plot(ax=axs[1],color='#bb8557',linewidth=.5)
if len(strict_edges):strict_edges.plot(ax=axs[1],color='#258775',linewidth=.6)
gpd.GeoSeries([boundary],crs=32640).boundary.plot(ax=axs[1],color='#202d3b',linewidth=1.3)
if len(routes):routes.head(4).plot(ax=axs[1],color='#294ec0',linewidth=1.2)
axs[1].set_title('Routing evidence and data gaps\nGreen lines: mapped pedestrian geometry; brown: road-based\nPink cells: at least one screening data-gap flag')
for ax in axs:ax.set_aspect('equal');ax.set_axis_off()
fig.legend([Patch(color=c) for c in colors.values()],['OSM height (unverified)','Floor estimate','GBA prediction','Unknown height'],loc='lower center',ncol=4,frameon=False)
fig.suptitle('ShadeShift build stage 1 | Business Bay community 346, 6.57 km²\nMapped administrative reference boundary; no field-verified navigation claim',fontsize=13)
fig.text(.02,.01,'© OpenStreetMap contributors, ODbL; GBA Zhu et al. 2025, CC BY-NC 4.0. Cell flags are screening heuristics, not a safety classification.',fontsize=8)
fig.tight_layout(rect=[0,.06,1,.91]);fig.savefig(ROOT/'outputs/maps/business_bay_district_coverage.png',dpi=150);plt.close(fig)
print(json.dumps({k:v for k,v in summary.items() if k!='routing_results'},indent=2),flush=True)
