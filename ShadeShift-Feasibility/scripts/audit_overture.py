import geopandas as gpd,json,pandas as pd
from shapely.geometry import Point
from model import number,write_json
from probe_sources import ROOT
a=gpd.read_file(ROOT/'data/raw/jlt_overture.geojson').to_crs(32640)
b=gpd.read_file(ROOT/'data/processed/jlt_buildings.geojson').to_crs(32640)
a['height_m']=a['height'].map(number)
a['floor_count']=a['num_floors'].map(lambda x:number(x,'levels'))
a['resolved']=a.height_m.fillna(a.floor_count*3.2)
c=gpd.GeoSeries([Point(55.1415,25.0715)],crs=4326).to_crs(32640).iloc[0].buffer(600)
def cov(x):
    return dict(count=len(x),explicit=int(x.height_m.notna().sum()),floor_only=int((x.height_m.isna()&x.floor_count.notna()).sum()),usable_pct=100*x.resolved.notna().mean(),area_weighted_pct=100*x[x.resolved.notna()].area.sum()/x.area.sum())
matches=[]
for i,row in b.iterrows():
    for j in a.sindex.query(row.geometry,predicate='intersects'):
        g=a.iloc[j].geometry; inter=row.geometry.intersection(g).area
        iou=inter/row.geometry.union(g).area
        if iou>=.5: matches.append(dict(osm_id=row.building_id,overture_id=a.iloc[j]['id'],iou=iou,osm_height=row.height_m,overture_height=a.iloc[j].resolved,osm_unknown=pd.isna(row.height_m),overture_usable=pd.notna(a.iloc[j].resolved)))
m=pd.DataFrame(matches)
fills=m[m.osm_unknown&m.overture_usable]
sources=a.sources.astype(str).value_counts().head(12).to_dict()
report=dict(core=cov(a[a.intersects(c)]),extraction=cov(a),columns=list(a.columns),matched_pairs=len(m),one_to_many_osm=int((m.groupby('osm_id').size()>1).sum()),potential_fills=int(fills.osm_id.nunique()),height_conflicts_over_5m=int(((m.osm_height-m.overture_height).abs()>5).sum()),sources=sources,matches=matches)
write_json(ROOT/'outputs/reports/overture.json',report)
print(json.dumps({k:v for k,v in report.items() if k not in ('matches','sources')},indent=2))
