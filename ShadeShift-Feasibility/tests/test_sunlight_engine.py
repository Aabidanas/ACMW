"""Explicit synthetic fixtures verify algorithms; real Dubai evidence is evaluated separately."""
import pathlib,sys,datetime,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import pytest,networkx as nx,geopandas as gpd,osmnx as ox
from shapely.geometry import LineString,box,GeometryCollection
from shapely.ops import unary_union
from pyproj import Transformer
from shadeshift_data.exposure import evaluate_steps
from shadeshift_data.solar import timestamp,solar_position,SunlightError
from shadeshift_data.routing_engine import SunlightRouter
from shadeshift_data.departure_optimizer import optimise_departure

class FakeShadows:
    dataset_id='SYNTHETIC_TEST_ONLY'
    def __init__(self,shade=None,unknown=None,night=False,dynamic=False):self.shade=shade if shade is not None else GeometryCollection();self.unknown=unknown if unknown is not None else GeometryCollection();self.night=night;self.dynamic=dynamic
    def state(self,value,scenario='central'):
        dt=timestamp(value);shade=self.shade
        if self.dynamic:shade=box(-1000,-1000,1000,1000) if dt.minute>=1 else GeometryCollection()
        return dict(shade=shade,unknown=self.unknown,state='night' if self.night else 'supported_daylight',cache_key='fixture_'+str(dt.minute if self.dynamic else self.night))

def step(line,supported=True):return dict(geometry=line,exposure_supported=supported,quality_flags=[])

def test_exposure_partitions_unknown_without_counting_it_as_confirmed_sun():
    r=evaluate_steps([step(LineString([(0,0),(100,0)]))],'2026-11-30T12:00:00+04:00',FakeShadows(box(0,-1,50,1),box(50,-1,75,1)),speed=1)
    assert r['modelled_shade_time_s']==pytest.approx(50)
    assert r['unknown_time_s']==pytest.approx(25)
    assert r['sun_outside_unknown_envelope_s']==pytest.approx(25)
    assert r['modelled_sun_time_s']==pytest.approx(50)
    assert r['longest_modelled_unshaded_s']==pytest.approx(50)

def test_time_dependent_exposure_changes_as_walker_progresses():
    r=evaluate_steps([step(LineString([(0,0),(120,0)]))],'2026-11-30T12:00:00+04:00',FakeShadows(dynamic=True),speed=1)
    assert r['modelled_sun_time_s']==60 and r['modelled_shade_time_s']==60

def test_unknown_path_and_night_are_distinct():
    line=LineString([(0,0),(100,0)])
    a=evaluate_steps([step(line,False)],'2026-11-30T12:00:00+04:00',FakeShadows(),speed=1)
    assert a['modelled_sun_time_s'] is None and a['unknown_time_s']==100
    n=evaluate_steps([step(line)],'2026-11-30T20:00:00+04:00',FakeShadows(night=True),speed=1)
    assert n['night_time_s']==100 and n['modelled_sun_time_s']==0 and n['modelled_shade_time_s']==0

def test_timestamp_and_low_sun():
    with pytest.raises(SunlightError):timestamp('2026-11-30T12:00:00')
    with pytest.raises(SunlightError):timestamp('not-a-date')
    assert timestamp('2026-11-30T08:00:00+00:00').hour==12
    assert solar_position('2026-11-30T17:00:00+04:00',25.19,55.267)['state']=='unsupported_low_sun'
    assert solar_position('2026-11-30T20:00:00+04:00',25.19,55.267)['state']=='night'

@pytest.fixture
def engine(tmp_path):
    G=nx.MultiDiGraph(crs='EPSG:32640',simplified=True)
    coords={0:(325000,2787000),1:(325100,2787000),2:(325200,2787000),3:(325100,2787060)}
    for n,(x,y) in coords.items():G.add_node(n,x=x,y=y)
    for u,v in [(0,1),(1,2),(0,3),(3,2)]:
        for a,b in [(u,v),(v,u)]:
            line=LineString([coords[a],coords[b]]);G.add_edge(a,b,length=line.length,geometry=line,quality_flags='[]',exposure_supported=True,osmid=u*10+v)
    ox.save_graphml(G,tmp_path/'walking_inside.graphml')
    gpd.GeoDataFrame([dict(name='synthetic_fixture',geometry=box(324980,2786980,325220,2787080))],crs=32640).to_crs(4326).to_file(tmp_path/'boundary.geojson',driver='GeoJSON')
    (tmp_path/'dataset.json').write_text(json.dumps(dict(walking_speed_m_s=1.3)))
    shaded=unary_union([LineString([coords[0],coords[3]]).buffer(3),LineString([coords[3],coords[2]]).buffer(3)])
    return SunlightRouter(tmp_path,shadow_engine=FakeShadows(shaded))

def endpoints():
    b=Transformer.from_crs(32640,4326,always_xy=True)
    return b.transform(325000,2787000),b.transform(325200,2787000)

def test_shaded_detour_and_hard_constraint(engine):
    a,z=endpoints();r=engine.compare(a,z,'2026-11-30T12:00:00+04:00',30)
    assert r['status']=='improvement_found' and r['additional_walking_time_s']<=30
    assert r['modelled_sun_reduction_s']>100
    zero=engine.compare(a,z,'2026-11-30T12:00:00+04:00',0)
    assert zero['status']=='no_improvement' and zero['additional_walking_time_s']==0

def test_zero_sun_baseline_and_deadline(engine):
    a,z=endpoints();engine.shadows=FakeShadows(night=True)
    r=engine.compare(a,z,'2026-11-30T20:00:00+04:00')
    assert r['status']=='no_improvement' and r['modelled_sun_reduction_pct'] is None
    late=engine.compare(a,z,'2026-11-30T20:00:00+04:00',arrival_deadline='2026-11-30T20:01:00+04:00')
    assert late['status']=='no_feasible_arrival' and late['recommendation'] is None

def test_bounded_departure_and_no_feasible_case(engine):
    a,z=endpoints();r=optimise_departure(engine,a,z,'2026-11-30T12:00:00+04:00','2026-11-30T12:20:00+04:00',max_wait_seconds=600)
    assert r['status']=='recommendation_found'
    assert r['recommendation']['waiting_time_s']<=600
    assert timestamp(r['recommendation']['arrival'])<=timestamp(r['arrival_deadline'])
    none=optimise_departure(engine,a,z,'2026-11-30T12:00:00+04:00','2026-11-30T12:01:00+04:00')
    assert none['status']=='no_feasible_departure'
    with pytest.raises(SunlightError):optimise_departure(engine,a,z,'2026-11-30T12:20:00+04:00','2026-11-30T12:00:00+04:00')
