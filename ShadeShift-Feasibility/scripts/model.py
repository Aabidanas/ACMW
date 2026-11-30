"""Flat-ground extrusions; geometry is always projected metres, never lon/lat."""
import math,re
import json
from shapely import make_valid
from shapely.geometry import Polygon,GeometryCollection
from shapely.affinity import translate
from shapely.ops import unary_union

def write_json(path,value):
    """Represent unavailable numeric values as JSON null, never nonstandard NaN."""
    clean=json.loads(json.dumps(value,default=str),parse_constant=lambda value:None)
    path.write_text(json.dumps(clean,indent=2,allow_nan=False),encoding='utf-8')

def number(value,kind='height'):
    if value is None: return None
    s=str(value).strip().lower()
    m=re.fullmatch(r'(\d+(?:\.\d+)?)\s*(m|metres|meters|ft|feet|\')?',s)
    if not m: return None
    n=float(m[1])*(0.3048 if m[2] in ('ft','feet',"'") else 1)
    if kind=='levels' and m[2]: return None
    return n if 0<n<=(1000 if kind=='height' else 250) else None

def polygons(g):
    g=make_valid(g)
    if g.geom_type=='Polygon': return [g]
    return [p for part in getattr(g,'geoms',[]) for p in polygons(part)]

def shadow(geometry,height,elevation,azimuth):
    if height is None or height<=0 or elevation<=0: return GeometryCollection()
    if elevation<10: raise ValueError('Below supported 10 degree elevation; buffer becomes unbounded')
    length=height/math.tan(math.radians(elevation))
    dx=-length*math.sin(math.radians(azimuth)); dy=-length*math.cos(math.radians(azimuth))
    swept=[]
    for p in polygons(geometry):
        swept.extend([p,translate(p,dx,dy)])
        # Sweep every exterior AND courtyard edge; union with endpoints preserves concavities.
        for ring in [p.exterior,*p.interiors]:
            for a,b in zip(ring.coords,list(ring.coords)[1:]):
                q=Polygon([a,b,(b[0]+dx,b[1]+dy),(a[0]+dx,a[1]+dy)])
                if q.area: swept.append(q)
    return unary_union(swept)

def exposure(line,shadows,speed=1.3):
    length=line.length
    shaded=min(length,max(0,line.intersection(shadows).length))
    return dict(length_m=length,shaded_m=shaded,sun_m=length-shaded,
                walk_s=length/speed,sun_s=(length-shaded)/speed)

def sunlight_runs(lines,shadows,speed=1.3):
    """Longest continuous direct-sun distance, retaining edge traversal order."""
    longest=current=0
    for line in lines:
        cut=line.intersection(shadows)
        parts=[cut] if cut.geom_type=='LineString' else list(getattr(cut,'geoms',[]))
        intervals=[]
        from shapely.geometry import Point
        for p in parts:
            if p.geom_type!='LineString' or p.is_empty: continue
            a=line.project(Point(p.coords[0]));b=line.project(Point(p.coords[-1]))
            intervals.append(sorted((a,b)))
        cursor=0
        for a,b in sorted(intervals):
            if a>cursor+1e-7: current+=a-cursor;longest=max(longest,current)
            if b>max(a,cursor)+1e-7: current=0
            cursor=max(cursor,b)
        if cursor<line.length: current+=line.length-cursor;longest=max(longest,current)
    return longest/speed
