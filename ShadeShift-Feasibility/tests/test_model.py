import sys,pathlib,math
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
import pytest
from model import shadow,number,exposure,sunlight_runs
from shapely.geometry import box,Polygon,MultiPolygon,LineString
from shapely.ops import unary_union,transform
from pyproj import Transformer

@pytest.mark.parametrize('h,e,w',[(20,45,20),(30,45,30),(20,30,34.641016),(20,60,11.547005)])
def test_lengths(h,e,w):
    s=shadow(box(0,0,1,1),h,e,180)
    assert s.bounds[3]-1==pytest.approx(w,abs=1e-5)
def test_direction():
    assert shadow(box(0,0,1,1),20,45,90).bounds[0]==pytest.approx(-20)
def test_night_unknown_low():
    assert shadow(box(0,0,1,1),None,45,90).is_empty
    assert shadow(box(0,0,1,1),20,-1,90).is_empty
    with pytest.raises(ValueError): shadow(box(0,0,1,1),20,5,90)
def test_invalid_multi():
    p=Polygon([(0,0),(2,2),(0,2),(2,0),(0,0)])
    assert shadow(p,10,45,180).is_valid
    assert shadow(MultiPolygon([box(0,0,1,1),box(5,0,6,1)]),10,45,180).is_valid
def test_nonconvex():
    p=Polygon([(0,0),(5,0),(5,1),(1,1),(1,5),(0,5)])
    s=shadow(p,1,45,180)
    assert s.area<s.convex_hull.area
def test_overlap_exposure():
    s=unary_union([box(0,-1,6,1),box(4,-1,8,1)])
    e=exposure(LineString([(0,0),(10,0)]),s)
    assert e['shaded_m']==8 and e['sun_m']==2
def test_continuous_sun_crosses_edge_boundary():
    lines=[LineString([(0,0),(10,0)]),LineString([(10,0),(20,0)])]
    assert sunlight_runs(lines,box(2,-1,5,1),1)==15
def test_continuous_sun_resets_at_shade():
    assert sunlight_runs([LineString([(0,0),(20,0)])],box(8,-1,10,1),1)==10
def test_crs():
    f=Transformer.from_crs(4326,32640,always_xy=True)
    b=Transformer.from_crs(32640,4326,always_xy=True)
    x,y=f.transform(55.1415,25.0715)
    assert b.transform(x,y)==pytest.approx((55.1415,25.0715),abs=1e-8)
@pytest.mark.parametrize('v,w', [('20 m',20),('100 ft',30.48),('0',None),('-1',None),('20;30',None),('1500',None),('abc',None)])
def test_parse(v,w): assert number(v)==w
