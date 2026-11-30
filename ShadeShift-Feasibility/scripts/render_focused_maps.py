"""Re-render cached real geometry with the Choithrams comparison; no model recomputation."""
import pathlib,os,json
ROOT=pathlib.Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'outputs/.mplconfig'))
import geopandas as gpd,osmnx as ox
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import Point
from audit_osm import simple_graph,path_edges
G=ox.load_graphml(ROOT/'data/processed/business_bay_walking.graphml');H=simple_graph(G)
b=gpd.read_file(ROOT/'data/processed/business_bay_combined.geojson').to_crs(32640)
f=json.loads((ROOT/'outputs/reports/focused_proof.json').read_text())
for hour in [9,12,15]:
    sh=gpd.read_file(ROOT/'data/processed'/f'business_bay_focused_shadow_{hour}.geojson').to_crs(32640)
    rr=[r for r in f['results'] if r.get('hour')==hour and r.get('scenario')=='combined' and r.get('destination',{}).get('name')=='Choithrams'][0]
    fig,ax=plt.subplots(figsize=(10,10))
    for source,color in [('unknown','#dddddd'),('osm_floor_estimate','#e6a641'),('osm_explicit','#446f9c'),('global_building_atlas','#985ab7')]:
        x=b[b.height_source.eq(source)]
        if len(x):x.plot(ax=ax,color=color)
    sh.plot(ax=ax,color='#222222',alpha=.22)
    edges=ox.graph_to_gdfs(G,nodes=False);edges.plot(ax=ax,color='#709b86',linewidth=.5)
    for key,color in [('baseline','#e23e42'),('best_evaluated','#114fe0')]:
        gpd.GeoSeries([d.get('geometry') for d in path_edges(H,rr[key]['path'])],crs=32640).plot(ax=ax,color=color,linewidth=2.5)
    for p in [f['pois'][0],f['pois'][-1]]:
        n=G.nodes[p['graph_node']];ax.plot(n['x'],n['y'],'ko',ms=3)
        label='Metro landside bus-stop access point' if p==f['pois'][0] else p['name']+' access point'
        ax.annotate(label,(n['x'],n['y']),fontsize=7)
    center=gpd.GeoSeries([Point(55.267,25.19)],crs=4326).to_crs(32640).iloc[0]
    ax.set_xlim(center.x-650,center.x+650);ax.set_ylim(center.y-650,center.y+650);ax.set_aspect('equal')
    ax.set_title(f'Business Bay | 2026-11-30 {hour:02d}:00 UAE | calculated flat-ground shadows\nBlue buildings: OSM heights; gold: floors; purple: GBA prediction; grey: unknown\nRed: shortest route; blue: best evaluated route (detour <= 120 seconds)\nModelled sun reduction {rr["sun_reduction_s"]/60:.2f} min; extra walk {rr["additional_walk_s"]/60:.2f} min\nPOI entrance links and pedestrian access NOT verified; see buffer limitations\nOSM contributors ODbL; GBA Zhu et al. 2025 CC BY-NC 4.0',fontsize=9)
    fig.savefig(ROOT/'outputs/maps'/f'business_bay_focused_{hour:02d}.png',dpi=140);plt.close(fig)
print('Rendered three cached focused maps.')
