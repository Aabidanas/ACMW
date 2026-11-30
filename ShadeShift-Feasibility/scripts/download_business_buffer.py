import math
from probe_sources import fetch
lat,lon=25.19,55.267;dy=1800/111320;dx=dy/math.cos(math.radians(lat))
# Single-box acquisition failed with the documented 50,000-node limit; use four tiles.
import xml.etree.ElementTree as ET
from probe_sources import RAW
merged={}
for i,(sx,sy) in enumerate([(-1,-1),(-1,1),(1,-1),(1,1)]):
    cx=lon+sx*dx/2;cy=lat+sy*dy/2
    name=f'business_bay_buffer_{i}.osm'
    row=fetch(name,'https://api.openstreetmap.org/api/0.6/map?bbox='+','.join(map(str,[cx-dx/2,cy-dy/2,cx+dx/2,cy+dy/2])),timeout=45)
    if row.get('status')!=200: raise RuntimeError('Incomplete buffer tile acquisition')
    for el in ET.parse(RAW/name).getroot():
        if el.tag in ('node','way','relation'): merged[(el.tag,el.attrib['id'])]=el
root=ET.Element('osm',version='0.6',generator='ShadeShift merged public API tiles')
for tag in ['node','way','relation']:
    for (kind,identifier),el in merged.items():
        if kind==tag: root.append(el)
ET.ElementTree(root).write(RAW/'business_bay_buffer.osm',encoding='utf-8',xml_declaration=True)
