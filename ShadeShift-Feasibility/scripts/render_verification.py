"""Render actual contributor footprints, height extrusions and explicit verification targets."""
import os,pathlib,json
ROOT=pathlib.Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'outputs/.mplconfig'))
import geopandas as gpd,osmnx as ox
from shapely.geometry import Point,box
from shapely.ops import unary_union,triangulate
from model import polygons,write_json
from audit_osm import simple_graph,path_edges
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.patches import Patch
t=json.loads((ROOT/'outputs/reports/verification_targets.json').read_text(encoding='utf-8'))
f=json.loads((ROOT/'outputs/reports/focused_proof.json').read_text(encoding='utf-8'))
r=next(x for x in f['results'] if x.get('hour')==12 and x.get('scenario')=='combined' and x.get('destination',{}).get('name')=='Choithrams')
b=gpd.read_file(ROOT/'data/processed/business_bay_combined.geojson').to_crs(32640).set_index('building_id')
G=ox.load_graphml(ROOT/'data/processed/business_bay_walking.graphml');H=simple_graph(G)
route_lines={key:[d['geometry'] for d in path_edges(H,r[key]['path'])] for key in ['baseline','best_evaluated']}
corridor=unary_union([x for a in route_lines.values() for x in a])
top=t['buildings'][:6]
palette=['#176fa1','#317fab','#498eb4','#609dbd','#78acc7','#90bbd0']
points=[]
for label,ep in [('P1',t['origin']),('P2',t['destination'])]:
    n=G.nodes[ep['graph_node']]
    points.append(dict(label=label,lon=ep['lon'],lat=ep['lat'],x=n['x'],y=n['y'],check=f'Check the actual {"bus stop" if label=="P1" else "shop entrance"} connection: POI is {ep["snap_distance_m"]:.1f} m from the graph node; no connector was invented.',way_ids=[]))
best=[x for x in t['route_sections'] if x['route']=='best_evaluated']
# Explicitly select the long west-side road, service road and shared Al Mustaqbal approach.
for label,way in [('P3',254244750),('P4',1095923678),('P5',484101121)]:
    x=next(x for x in best if way in x['way_ids']);n=gpd.GeoSeries([Point(x['lon'],x['lat'])],crs=4326).to_crs(32640).iloc[0]
    points.append(dict(label=label,lon=x['lon'],lat=x['lat'],x=n.x,y=n.y,check=f'{x["length_m"]:.0f} m mapped {x["highway"]} section. Sidewalk tags: {x["sidewalk"] or "absent"}. Verify which side is walkable, crossings, public access and the real sidewalk position.',way_ids=x['way_ids']))
fig,ax=plt.subplots(figsize=(11,10))
b.plot(ax=ax,color='#e8e8e8',edgecolor='white',linewidth=.4)
sh=gpd.read_file(ROOT/'data/processed/business_bay_focused_shadow_12.geojson').to_crs(32640)
sh.plot(ax=ax,color='#b1b7bd',alpha=.45)
for key,color in [('baseline','#da3946'),('best_evaluated','#1457dc')]:gpd.GeoSeries(route_lines[key],crs=32640).plot(ax=ax,color=color,linewidth=2.8)
for item,color in zip(top,palette):
    geom=b.loc[item['building_id']].geometry
    gpd.GeoSeries([geom],crs=32640).plot(ax=ax,color=color,edgecolor='#083d60',linewidth=.7)
    pt=geom.representative_point();ax.annotate(item['label'],(pt.x,pt.y),xytext=(5,5),textcoords='offset points',fontsize=11,fontweight='bold',bbox=dict(boxstyle='round,pad=.15',fc='white',ec=color,alpha=.95))
for pt in points:
    ax.scatter(pt['x'],pt['y'],s=65,c='#e28421',edgecolors='white',zorder=10)
    offsets={'P1':(-2,-20),'P2':(8,-10),'P3':(-33,6),'P4':(7,-18),'P5':(10,8)}
    ax.annotate(pt['label'],(pt['x'],pt['y']),xytext=offsets[pt['label']],textcoords='offset points',fontsize=10,fontweight='bold',bbox=dict(fc='#fff1da',ec='#e28421',boxstyle='round,pad=.15'),zorder=11)
minx,miny,maxx,maxy=corridor.bounds
ax.set_xlim(minx-55,maxx+65);ax.set_ylim(miny-65,maxy+110);ax.set_aspect('equal')
ax.set_title('What to verify in Business Bay — 12:00 UAE, November 30, 2026\nB1–B6: buildings driving the modelled saving | P1–P5: walking checks\nRed: shortest graph route | Blue: shade-focused graph route',fontsize=12,pad=15)
ax.ticklabel_format(useOffset=False,style='plain');ax.set_xlabel('UTM east (metres)');ax.set_ylabel('UTM north (metres)')
fig.text(.06,.025,'Grey = predicted shade, not observation. OSM road centre lines may differ from actual sidewalks.\nBuilding names/heights are OSM attributes, not independently verified. © OpenStreetMap contributors, ODbL; GBA Zhu et al. 2025, CC BY-NC 4.0.',fontsize=8)
fig.tight_layout(rect=[0,.06,1,1]);fig.savefig(ROOT/'outputs/maps/business_bay_verification_map.png',dpi=160);plt.close(fig)
# Geographic 3D view: six real contributor footprints, same metric horizontal/vertical scale.
fig=plt.figure(figsize=(12,8));ax=fig.add_subplot(111,projection='3d')
originx=minx;originy=miny
for item,color in zip(top,palette):
    geom=b.loc[item['building_id']].geometry;h=item['height_m'];mh=item['min_height_m'];faces=[]
    for poly in polygons(geom):
        for ring in [poly.exterior,*poly.interiors]:
            cs=list(ring.coords)
            for a,z in zip(cs,cs[1:]):faces.append([(a[0]-originx,a[1]-originy,mh),(z[0]-originx,z[1]-originy,mh),(z[0]-originx,z[1]-originy,h),(a[0]-originx,a[1]-originy,h)])
        for tri in triangulate(poly):
            if poly.covers(tri):faces.append([(x-originx,y-originy,h) for x,y in list(tri.exterior.coords)[:-1]])
    ax.add_collection3d(Poly3DCollection(faces,facecolors=color,edgecolors='#155173',linewidths=.12,alpha=.85))
    pt=geom.representative_point();ax.text(pt.x-originx,pt.y-originy,h+10,f'{item["label"]}\n{h:.0f} m',ha='center',fontsize=10,fontweight='bold')
for key,color in [('baseline','#da3946'),('best_evaluated','#1457dc')]:
    for line in route_lines[key]:ax.plot([x-originx for x,y in line.coords],[y-originy for x,y in line.coords],zs=1,color=color,lw=2)
ax.set_xlim(-30,maxx-minx+35);ax.set_ylim(-30,maxy-miny+90);ax.set_zlim(0,290)
ax.set_box_aspect((maxx-minx+65,maxy-miny+120,290));ax.view_init(elev=24,azim=-58)
ax.set_xlabel('East (m, relative)');ax.set_ylabel('North (m, relative)');ax.set_zlabel('Model height (m)')
ax.set_title('Six real building footprints extruded to recorded OSM heights\nSimplified blocks: not surveyed 3D buildings or exact roof shapes',fontsize=13,pad=12)
labels=[f'{i["label"]}: {i["name"] if not i["name"].startswith("Unnamed") else "Unnamed tower"} — {i["height_m"]:.0f} m' for i in top]
fig.legend([Patch(facecolor=c) for c in palette],labels,loc='lower center',ncol=2,frameon=False,fontsize=9,bbox_to_anchor=(.5,.035))
fig.text(.05,.015,'Other buildings omitted for clarity. Heights are explicit OSM tags, not verified measurements. © OpenStreetMap contributors, ODbL.',fontsize=8)
fig.subplots_adjust(left=0,right=1,bottom=.18,top=.9);fig.savefig(ROOT/'outputs/maps/business_bay_buildings_3d.png',dpi=160);plt.close(fig)
write_json(ROOT/'outputs/reports/verification_checkpoints.json',points)
doc=['# Business Bay — exact verification targets','', 'For the November 30, 2026 noon bus-stop-access-point → Choithrams-access-point comparison. This is a model audit, not walking directions.','', '## Start with these six buildings','', '| Label | OSM name | Model height | Floors tagged | Coordinate (lat, lon) | Fixed-route saving lost if this building alone is omitted |','| --- | --- | --- | --- | --- | --- |']
for x in top:doc.append(f'| {x["label"]} | [{x["name"]}]({x["osm_url"]}) | {x["height_m"]:.0f} m, explicit OSM | {x["osm_levels_raw"]} | {x["lat"]:.6f}, {x["lon"]:.6f} | {x["effect_on_sun_saving_s"]:.1f} s |')
doc.extend(['','Names, heights and floor counts above are mapped attributes. They have not been independently verified. Do not guess the unnamed tower’s name. Check that the footprint outlines the tower rather than its podium, that the height covers the relevant roof/walls, and whether other structures or canopies affect the walking side. Use a building owner/developer source or identifiable public record and record its URL/date. Floor count alone does not verify metre height.','', 'The last column removes one building while keeping all other shadows and both routes fixed. Overlaps mean these values must not be added as a partition of the total saving. All six have explicit OSM heights; none is a GBA prediction. The modelled noon saving for these two fixed paths is unchanged by omitting GBA fills, but that does not verify OSM heights.','', '## Walking checks',''])
for x in points:
    links=', '.join(f'[OSM way {i}](https://www.openstreetmap.org/way/{i})' for i in x['way_ids'])
    doc.extend([f'### {x["label"]} — {x["lat"]:.6f}, {x["lon"]:.6f}', '', x['check']+(' '+links if links else ''),''])
doc.extend(['## Most important limitation','','P3–P5 are modelled along road geometry, with sparse sidewalk detail. A sidewalk on the other side of the street can receive different shade. The 3.69-minute saving must be re-evaluated on the actual walkable polylines before being advertised as verified. Checking that a road exists is not sufficient. Use existing imagery or local knowledge first; there is no need to travel to verify this during the hackathon. Do not enter private areas or cross a road solely to match the plotted line.','', '## Visuals','','![Verification map](outputs/maps/business_bay_verification_map.png)','','![Six building extrusions](outputs/maps/business_bay_buildings_3d.png)','','## Reproduction check','','The initial combined building crop, with the same parent exclusions/minimum heights as the focused proof, exactly reproduces the cached comparison: baseline and alternative sunlight differences are below 0.01 seconds. See `outputs/reports/verification_targets.json` for all 11 contributing buildings, source IDs and all route sections.'])
(ROOT/'VERIFICATION_TARGETS.md').write_text('\n'.join(doc),encoding='utf-8')
print('Rendered verification map and geographic 3D extrusion; wrote VERIFICATION_TARGETS.md')
