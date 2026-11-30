"""Synthetic metric geometry fixtures test topology; they are not Dubai observations."""
import sys,pathlib,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import pytest,networkx as nx,osmnx as ox,geopandas as gpd
from shapely.geometry import box,LineString
from pyproj import Transformer
from shadeshift_data import DistrictRouter,RoutingError

@pytest.fixture
def router(tmp_path):
    G=nx.MultiDiGraph(crs='EPSG:32640',simplified=True)
    coords={0:(325000,2787000),1:(325100,2787000),2:(325200,2787000),3:(325300,2787050),4:(325320,2787050)}
    for n,(x,y) in coords.items():G.add_node(n,x=x,y=y)
    for u,v in [(0,1),(1,2),(3,4)]:
        for a,z in [(u,v),(v,u)]:
            line=LineString([coords[a],coords[z]])
            G.add_edge(a,z,length=line.length,geometry=line,osmid=u*10+v,quality_flags='[]',exposure_supported=True)
    for filename in ['walking_inside.graphml','walking_mapped_paths.graphml','walking_halo.graphml']:ox.save_graphml(G,tmp_path/filename)
    gpd.GeoDataFrame([dict(name='synthetic_test_only',geometry=box(324980,2786980,325340,2787100))],crs=32640).to_crs(4326).to_file(tmp_path/'boundary.geojson',driver='GeoJSON')
    (tmp_path/'dataset.json').write_text('{}');return DistrictRouter(tmp_path)

def coord(x,y=0):return Transformer.from_crs(32640,4326,always_xy=True).transform(325000+x,2787000+y)
@pytest.mark.parametrize('start,end,expected',[(5,95,90),(95,5,90),(5,195,190),(0,200,200)])
def test_edge_snapping_preserves_distance_and_direction(router,start,end,expected):
    r=router.route(coord(start),coord(end))
    assert r['distance_m']==pytest.approx(expected,abs=.001)
def test_off_network_distance_not_invented_as_connector(router):
    r=router.route(coord(25,15),coord(190))
    assert r['distance_m']==pytest.approx(165,abs=.001)
    assert r['origin_access_point']['off_network_distance_m']==pytest.approx(15,abs=.001)
    assert r['origin_access_point']['last_metre_connection']=='unverified_not_included'
def test_disconnected_components_return_error(router):
    with pytest.raises(RoutingError,match='No connected'):router.route(coord(20),coord(310,50))
def test_outside_and_far_snap_rejected(router):
    with pytest.raises(RoutingError,match='outside'):router.route(coord(500),coord(10))
    with pytest.raises(RoutingError) as error:router.route(coord(50,90),coord(10),max_snap_m=20)
    assert error.value.code=='no_nearby_path'
def test_mapped_water_endpoint_rejected(router):
    router.water=box(325040,2787010,325060,2787030)
    with pytest.raises(RoutingError,match='mapped water'):router.route(coord(50,20),coord(10))
def test_edge_splitting_does_not_invent_reverse_oneway_path(router):
    router.graph.remove_edges_from([(1,0,k) for k in list(router.graph[1][0])]+[(2,1,k) for k in list(router.graph[2][1])])
    router.edges=ox.graph_to_gdfs(router.graph,nodes=False)
    assert router.route(coord(5),coord(195))['distance_m']==pytest.approx(190,abs=.001)
    with pytest.raises(RoutingError,match='No connected'):router.route(coord(195),coord(5))

def test_36_point_3_m_gap_routes_between_mapped_points_without_counting_connector(router):
    r=router.route(coord(50,36.3),coord(190))
    assert r['origin_access_point']['off_network_distance_m']==pytest.approx(36.3,abs=.001)
    assert r['origin_access_point']['access_adjusted'] is True
    assert r['distance_m']==pytest.approx(140,abs=.001)
    assert r['origin_access_point']['last_metre_connection']=='unverified_not_included'

def test_distant_points_need_explicit_suggested_access_selection(router):
    with pytest.raises(RoutingError) as error:router.prepare(coord(50,90),coord(190),max_snap_m=50)
    assert error.value.code=='no_nearby_path'
    detail=error.value.details[0]
    assert detail['endpoint']=='origin'
    assert detail['suggested_access_point']['off_network_distance_m']==pytest.approx(90,abs=.001)

def test_nearby_candidate_search_does_not_associate_across_water(router):
    router.water=box(324900,2787005,325400,2787015)
    with pytest.raises(RoutingError) as error:router.prepare(coord(50,20),coord(190))
    assert error.value.code=='no_nearby_path'

def test_point_on_mapped_bridge_is_not_rejected_as_open_water(router):
    router.water=box(325040,2786998,325060,2787002)
    for u,v in [(0,1),(1,0)]:
        for edge in router.graph[u][v].values():edge['bridge']='yes'
    router.edges=ox.graph_to_gdfs(router.graph,nodes=False)
    assert router.route(coord(50),coord(190))['distance_m']==pytest.approx(140,abs=.001)

def test_small_isolated_nearest_path_can_fall_back_to_nearby_connected_path(router):
    G=router.graph
    for i,(x,y) in enumerate([(325040,2787005),(325060,2787005)],10):G.add_node(i,x=x,y=y)
    for u,v in [(10,11),(11,10)]:
        line=LineString([(G.nodes[u]['x'],G.nodes[u]['y']),(G.nodes[v]['x'],G.nodes[v]['y'])])
        G.add_edge(u,v,length=line.length,geometry=line,quality_flags='[]',exposure_supported=True,osmid=999)
    router.edges=ox.graph_to_gdfs(G,nodes=False)
    r=router.route(coord(50,6),coord(190))
    assert r['origin_access_point']['selection']=='nearby_connected_mapped_point'
    assert r['origin_access_point']['off_network_distance_m']==pytest.approx(6,abs=.001)
    assert r['distance_m']==pytest.approx(140,abs=.001)
