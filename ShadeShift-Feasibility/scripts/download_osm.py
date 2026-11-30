"""Small main-API map extracts as fallback when Overpass fails."""
import math,json
from probe_sources import fetch,ROOT
areas={'jlt':(25.0715,55.1415),'marina':(25.0805,55.1390),'business_bay':(25.1900,55.2670)}
boxes={}
for name,(lat,lon) in areas.items():
    # 600m network circle and initial 600m extra building buffer (NOT complete for tall towers).
    dy=1200/111320; dx=dy/math.cos(math.radians(lat))
    bbox=[lon-dx,lat-dy,lon+dx,lat+dy]; boxes[name]=dict(center=[lat,lon],bbox=bbox,network_radius_m=600,building_halfwidth_m=1200)
    url='https://api.openstreetmap.org/api/0.6/map?bbox='+','.join(map(str,bbox))
    fetch(name+'.osm',url,timeout=45)
(ROOT/'data/raw/study_areas.json').write_text(json.dumps(boxes,indent=2))
