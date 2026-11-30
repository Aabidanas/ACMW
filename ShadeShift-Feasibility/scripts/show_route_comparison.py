"""Replay the claimed noon comparison from cached geometries and plot the result."""
import os,pathlib,json
ROOT=pathlib.Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'outputs/.mplconfig'))
import osmnx as ox,geopandas as gpd
from shapely.ops import unary_union
from audit_osm import simple_graph,path_edges
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
data=json.loads((ROOT/'outputs/reports/focused_proof.json').read_text(encoding='utf-8'))
r=next(x for x in data['results'] if x.get('hour')==12 and x.get('scenario')=='combined' and x.get('destination',{}).get('name')=='Choithrams')
H=simple_graph(ox.load_graphml(ROOT/'data/processed/business_bay_walking.graphml'))
sh=unary_union(list(gpd.read_file(ROOT/'data/processed/business_bay_focused_shadow_12.geojson').to_crs(32640).geometry))
rows=[]
for key,label in [('baseline','Shortest route'),('best_evaluated','Shade-focused route')]:
    lines=[d['geometry'] for d in path_edges(H,r[key]['path'])]
    length=sum(x.length for x in lines);shade=sum(x.intersection(sh).length for x in lines)
    walk=length/1.3;sun=(length-shade)/1.3
    assert abs(walk-r[key]['walk_s'])<.01
    assert abs(sun-r[key]['sun_s'])<.01
    rows.append(dict(label=label,distance_m=length,walk_s=walk,sun_s=sun,shade_s=shade/1.3))
fig,ax=plt.subplots(figsize=(11,4.5))
for y,row in zip([1,0],rows):
    su=row['sun_s']/60;sd=row['shade_s']/60
    ax.barh(y,su,color='#efaa37',height=.43,label='Predicted direct sun' if y==1 else None)
    ax.barh(y,sd,left=su,color='#5c84a6',height=.43,label='Predicted shade' if y==1 else None)
    for x,value in [(su/2,row['sun_s']),(su+sd/2,row['shade_s'])]:
        ax.text(x,y,f'{int(round(value))//60}:{int(round(value))%60:02d}',ha='center',va='center',color='#162735' if x==su/2 else 'white',fontsize=13,fontweight='bold')
    ax.text(su+sd+.17,y,f'{int(round(row["walk_s"]))//60}:{int(round(row["walk_s"]))%60:02d} total\n{row["distance_m"]:,.0f} m',va='center',fontsize=10)
ax.set_yticks([1,0],[x['label'] for x in rows]);ax.set_xlim(0,17);ax.set_ylim(-.6,1.75)
ax.set_xlabel('Walking time (minutes); segment labels are minutes:seconds')
ax.set_title('Business Bay • November 30, 2026 • 12:00 UAE\nMetro landside bus-stop access point → Choithrams access point',loc='left',fontsize=12,pad=15)
ax.legend(loc='upper left',ncol=2,frameon=False)
ax.spines[['top','right','left']].set_visible(False);ax.tick_params(axis='y',length=0);ax.grid(axis='x',alpha=.15);ax.set_axisbelow(True)
sun_saved=rows[0]['sun_s']-rows[1]['sun_s'];extra=rows[1]['walk_s']-rows[0]['walk_s']
fig.text(.02,.075,f'{sun_saved/60:.2f} min less predicted sun ({100*sun_saved/rows[0]["sun_s"]:.1f}%) for {extra/60:.2f} min extra walking',fontsize=12,fontweight='bold')
fig.text(.02,.025,'Calculated from real mapped geometry and predicted shadows; not observed sunlight. Heights, entrances and walking access need verification.',fontsize=8)
fig.tight_layout(rect=[0,.13,1,1]);fig.savefig(ROOT/'outputs/maps/business_bay_noon_time_comparison.png',dpi=160);plt.close(fig)
result=dict(status='replay_matches_saved_results_within_0.01_seconds',source='focused_proof.json; cached UTM graph polylines intersected with cached noon shadow union',routes=rows,sun_saved_s=sun_saved,additional_walk_s=extra)
(ROOT/'outputs/reports/noon_comparison_replay.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
