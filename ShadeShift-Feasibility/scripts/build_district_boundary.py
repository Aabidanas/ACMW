"""Build Business Bay community 346 from the actual OSM boundary relation."""
import xml.etree.ElementTree as ET,json,math,pathlib
import geopandas as gpd
from shapely.geometry import LineString,box
from shapely.ops import polygonize,unary_union
from model import write_json
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'data/processed/district';OUT.mkdir(parents=True,exist_ok=True)
raw=ET.parse(ROOT/'data/raw/business_bay_boundary_full.osm').getroot()
nodes={e.attrib['id']:(float(e.attrib['lon']),float(e.attrib['lat'])) for e in raw.findall('node')}
ways={e.attrib['id']:e for e in raw.findall('way')}
rel=next(e for e in raw.findall('relation') if e.attrib['id']=='18471755')
tags={t.attrib['k']:t.attrib['v'] for t in rel.findall('tag')}
rings={}
for role in ['outer','inner']:
    lines=[LineString([nodes[n.attrib['ref']] for n in ways[m.attrib['ref']].findall('nd')]) for m in rel.findall('member') if m.attrib['type']=='way' and m.attrib.get('role','outer')==role]
    rings[role]=unary_union(list(polygonize(unary_union(lines))))
boundary=rings['outer'].difference(rings['inner'])
assert boundary.is_valid and not boundary.is_empty
district=gpd.GeoDataFrame([dict(name='Business Bay',community_code=346,source='OpenStreetMap relation/18471755',boundary_status='mapped_community_boundary_not_cadastral_certification',geometry=boundary)],crs=4326).to_crs(32640)
district.to_crs(4326).to_file(OUT/'boundary.geojson',driver='GeoJSON')
minimum_elevation=25;maximum_height=1000;buffer_m=2200
required=maximum_height/math.tan(math.radians(minimum_elevation));assert buffer_m>=required
region=district.geometry.iloc[0].buffer(buffer_m)
gpd.GeoDataFrame([dict(buffer_m=buffer_m,min_supported_solar_elevation_deg=minimum_elevation,height_ceiling_m=maximum_height,geometry=region)],crs=32640).to_crs(4326).to_file(OUT/'building_acquisition_region.geojson',driver='GeoJSON')
sources=[]
areas=json.loads((ROOT/'data/raw/study_areas.json').read_text())
for name,a in areas.items():
    if name!='business_bay':continue
    sources.append(dict(file='business_bay.osm',bbox=a['bbox'],cached=True))
lat,lon=25.19,55.267;dy=1800/111320;dx=dy/math.cos(math.radians(lat))
for i,(sx,sy) in enumerate([(-1,-1),(-1,1),(1,-1),(1,1)]):
    cx=lon+sx*dx/2;cy=lat+sy*dy/2
    sources.append(dict(file=f'business_bay_buffer_{i}.osm',bbox=[cx-dx/2,cy-dy/2,cx+dx/2,cy+dy/2],cached=True))
cache_union=unary_union(list(gpd.GeoSeries([box(*x['bbox']) for x in sources],crs=4326).to_crs(32640)))
uncovered=region.difference(cache_union);tile_size=1500
minx,miny,maxx,maxy=region.bounds;tiles=[]
for x in range(math.floor(minx/tile_size)*tile_size,math.ceil(maxx/tile_size)*tile_size,tile_size):
    for y in range(math.floor(miny/tile_size)*tile_size,math.ceil(maxy/tile_size)*tile_size,tile_size):
        tile=box(x,y,x+tile_size,y+tile_size)
        if tile.intersection(uncovered).area<1:continue
        bounds=list(gpd.GeoSeries([tile],crs=32640).to_crs(4326).total_bounds)
        tiles.append(dict(file=f'district_tile_{x}_{y}.osm',bbox=bounds,cached=False))
info=dict(name='Business Bay',community_code=346,source_url='https://www.openstreetmap.org/relation/18471755',api_url='https://api.openstreetmap.org/api/0.6/relation/18471755/full',relation_version=rel.attrib.get('version'),relation_timestamp=rel.attrib.get('timestamp'),tags=tags,crs='EPSG:32640',district_area_km2=district.area.iloc[0]/1e6,district_bbox_lonlat=list(boundary.bounds),building_buffer_m=buffer_m,required_buffer_m=required,min_supported_solar_elevation_deg=minimum_elevation,height_ceiling_m=maximum_height,building_acquisition_area_km2=region.area/1e6,cached_source_files=sources,new_tiles=tiles,independent_context_source='https://www.dsc.gov.ae/Report/DSC_SYB_2024_01_02.pdf',independent_context='Dubai Statistics Center identifies Business Bay as community 346 and rounds area to 6.6 km2; this does not certify the OSM polygon.')
write_json(ROOT/'outputs/reports/district_boundary.json',info)
print(json.dumps({k:v for k,v in info.items() if k not in ['tags','new_tiles','cached_source_files']},indent=2));print('New tiles:',len(tiles))
