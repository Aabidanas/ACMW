"""Crop official EPSG:3857 polygons, join LoD1 attributes by documented key."""
import json,time
import geopandas as gpd,pandas as pd,numpy as np
from shapely.geometry import Point,box
from shapely import make_valid
from pyproj import Transformer
from probe_sources import ROOT
from model import number,write_json
start=time.perf_counter(); areas=json.loads((ROOT/'data/raw/study_areas.json').read_text())
to3857=Transformer.from_crs(4326,3857,always_xy=True)
# Read geometry with GDAL bbox filtering rather than loading complete tile geometries.
frames=[]
for name,area in areas.items():
    w,s,e,n=area['bbox'];x1,y1=to3857.transform(w,s);x2,y2=to3857.transform(e,n)
    for component in ['odbl','polygon']:
        f=gpd.read_file(ROOT/'data/raw'/f'gba_dubai_{component}.geojson',bbox=(x1,y1,x2,y2))
        assert f.crs.to_epsg()==3857, f.crs
        f['key']=f.source.astype(str)+f.id.astype(str)+f.region.astype(str)
        f['component']=component; f['area_name']=name; frames.append(f)
        print(name,component,len(f),flush=True)
g=gpd.GeoDataFrame(pd.concat(frames,ignore_index=True),crs=3857)
heights=json.loads((ROOT/'data/raw/gba_dubai_heights.json').read_bytes())
g['height_m']=g.key.map(lambda k:number(heights.get(k,{}).get('height')))
g['var']=g.key.map(lambda k:heights.get(k,{}).get('var'))
g['height_source']='global_building_atlas';g['height_is_estimated']=True
del heights
g=g.to_crs(32640);g.geometry=g.geometry.map(make_valid)
summaries=[]
for name,area in areas.items():
    a=g[g.area_name.eq(name)].copy(); a=a.drop_duplicates('key')
    lat,lon=area['center']; c=gpd.GeoSeries([Point(lon,lat)],crs=4326).to_crs(32640).iloc[0].buffer(600)
    b=gpd.read_file(ROOT/'data/processed'/f'{name}_buildings.geojson').to_crs(32640)
    matches=[]
    for i,row in b.iterrows():
        for j in a.sindex.query(row.geometry,predicate='intersects'):
            z=a.iloc[j];inter=row.geometry.intersection(z.geometry).area
            iou=inter/row.geometry.union(z.geometry).area
            if iou>=.5:
                matches.append(dict(osm_id=row.building_id,gba_id=z.key,iou=iou,osm_height=row.height_m,gba_height=z.height_m,osm_area_m2=row.geometry.area,area_name=name))
    m=pd.DataFrame(matches)
    one=m.groupby('osm_id').size();two=m.groupby('gba_id').size()
    safe=m[m.osm_id.map(one).eq(1)&m.gba_id.map(two).eq(1)&m.iou.ge(.7)&m.gba_height.notna()]
    fills=safe[safe.osm_height.isna()]
    for r in fills.itertuples():
        mask=b.building_id.eq(r.osm_id); b.loc[mask,'height_m']=r.gba_height
        b.loc[mask,'height_source']='global_building_atlas';b.loc[mask,'height_is_estimated']=True
        b.loc[mask,'source_dataset']='GBA.LoD1 + matched OSM footprint'
        b.loc[mask,'data_quality_flag']='predicted_height_unvalidated_dubai'
    def coverage(z):
        valid=z.height_m.notna()
        return dict(buildings=len(z),usable=int(valid.sum()),usable_pct=float(100*valid.mean()),area_weighted_pct=float(100*z[valid].area.sum()/z.area.sum()))
    known=m[m.osm_height.notna()&m.gba_height.notna()].copy()
    known['delta_m']=known.gba_height-known.osm_height
    high=known[known.osm_height>=100]
    core=b[b.intersects(c)]
    summary=dict(area=name,gba_core=coverage(a[a.intersects(c)]),gba_extraction=coverage(a),matched_pairs=len(m),ambiguous_osm=int((one>1).sum()),ambiguous_gba=int((two>1).sum()),conservative_unknown_fills=len(fills),combined_core=coverage(core),combined_extraction=coverage(b),median_delta_vs_osm_m=float(known.delta_m.median()),median_abs_delta_vs_osm_m=float(known.delta_m.abs().median()),highrise_matches=len(high),highrise_median_ratio=float((high.gba_height/high.osm_height).median()),largest_conflicts=known.reindex(known.delta_m.abs().sort_values(ascending=False).index).head(15).to_dict('records'),runtime_total_s=time.perf_counter()-start)
    summaries.append(summary)
    a.to_crs(4326).to_file(ROOT/'data/processed'/f'{name}_gba.geojson',driver='GeoJSON')
    b.to_crs(4326).to_file(ROOT/'data/processed'/f'{name}_combined.geojson',driver='GeoJSON')
    m.to_csv(ROOT/'outputs/reports'/f'{name}_gba_matches.csv',index=False)
    print(json.dumps(summary,default=str),flush=True)
write_json(ROOT/'outputs/reports/gba.json',summaries)
