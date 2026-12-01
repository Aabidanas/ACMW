"""HTTP contract tests using the real engine on explicitly synthetic geography."""
import json
import threading

import geopandas as gpd
import osmnx as ox
import pytest
from fastapi.testclient import TestClient
from shapely import transform
from shapely.geometry import box

from backend.app import create_app
from backend.service import DistrictService
from shadeshift_data.solar import solar_position
from test_sunlight_engine import engine, endpoints


@pytest.fixture
def service(engine):
    service = DistrictService.__new__(DistrictService)
    service.data_dir = engine.router.data_dir
    service.engines = {'screening': engine}
    service.shadows = engine.shadows
    service.dataset_id = 'SYNTHETIC_TEST_ONLY'
    service.metadata = dict(name='Synthetic HTTP test fixture')
    service.boundary = transform(engine.router.boundary, engine.router.backward, interleaved=False)
    service.buildings = gpd.GeoDataFrame([
        dict(height_m=None, height_source='unknown', quality_flag='fixture', geometry=box(325000, 2787000, 325020, 2787020))
    ], crs=32640).to_crs(4326)
    service.lock = threading.Lock()
    service.map_context = dict(roads={'type': 'FeatureCollection', 'features': []},
                               water={'type': 'FeatureCollection', 'features': []},
                               places={'type': 'FeatureCollection', 'features': []}, attribution='Synthetic fixture only')
    service.shadows.minimum = 25
    service.shadows.bucket_seconds = 300
    engine.structure_review = dict(review_targets=0, verified_elevations_applied=0)
    original = service.shadows.state
    def state(value, scenario):
        return dict(**original(value, scenario), solar=solar_position(value, 25.19, 55.267))
    service.shadows.state = state
    return service


@pytest.fixture
def client(service):
    with TestClient(create_app(service_factory=lambda directory: service)) as client:
        yield client


def journey(**values):
    a, z = endpoints()
    return dict(origin=a, destination=z, departure='2026-11-30T12:00:00+04:00', **values)


def test_coverage_contract_and_health_remain_available_while_busy(client, service):
    with service.computation():
        assert client.get('/health').json()['status'] == 'ready'
        response = client.get('/api/coverage')
    body = response.json()
    assert body['dataset_id'] == 'SYNTHETIC_TEST_ONLY'
    assert body['request_id'] == response.headers['X-Request-ID']
    assert body['result']['coordinate_order'] == 'longitude,latitude'
    assert body['result']['boundary']['geometry']['type'] == 'Polygon'
    assert body['result']['limits']['max_departures'] == 25
    assert body['result']['limits']['max_snap_m'] == 100
    assert body['result']['limits']['max_location_accuracy_m'] == 35


def test_conditions_badge_remains_independent_of_busy_routing(client, service):
    class FixtureConditions:
        def get(self):return dict(status='unavailable',reason='synthetic_fixture')
    client.app.state.conditions=FixtureConditions()
    with service.computation():
        response=client.get('/api/conditions')
    assert response.status_code==200
    assert response.json()['result']['reason']=='synthetic_fixture'


def test_access_suggestion_survives_http_error(client, service, monkeypatch):
    from shadeshift_data.routing import RoutingError
    details = [dict(endpoint='origin', suggested_access_point=dict(coordinate=[55.26, 25.19], off_network_distance_m=120))]
    def unavailable(*args, **kwargs):
        raise RoutingError('Choose a mapped access point', 'no_nearby_path', details)
    monkeypatch.setattr(service.engines['screening'], 'compare', unavailable)
    response = client.post('/api/routes/compare', json=journey())
    assert response.status_code == 422
    assert response.json()['error']['details'] == details


@pytest.mark.parametrize('patch', [
    {'origin': [55]}, {'origin': [181, 25]}, {'destination': [55, 91]},
    {'origin': [True, 25]}, {'origin': ['55', 25]},
    {'departure': '2026-11-30T12:00:00'}, {'departure': 1796040000},
    {'max_detour_seconds': -1}, {'max_detour_seconds': 1801},
    {'mode': 'invented'}, {'wind_speed': 10},
])
def test_bad_requests_are_structured_422(client, patch):
    payload = journey(); payload.update(patch)
    r = client.post('/api/routes/compare', json=payload)
    assert r.status_code == 422
    assert r.json()['error']['code'] == 'invalid_request'
    assert r.json()['error']['details']


def test_malformed_json_and_missing_timestamp(client):
    r = client.post('/api/routes/compare', content='{broken', headers={'Content-Type': 'application/json'})
    assert r.status_code == 422 and r.json()['error']['code'] == 'invalid_request'
    assert client.get('/api/shadows').status_code == 422


def test_real_engine_adapter_preserves_constraints_geometry_and_offset(client):
    payload = journey(max_detour_seconds=30)
    payload['departure'] = '2026-11-30T08:00:00+00:00'
    r = client.post('/api/routes/compare', json=payload)
    assert r.status_code == 200
    result = r.json()['result']
    assert result['departure'] == '2026-11-30T12:00:00+04:00'
    assert result['status'] == 'improvement_found'
    assert result['recommendation']['geometry']['type'] == 'LineString'
    assert result['additional_walking_time_s'] <= 30
    zero = client.post('/api/routes/compare', json=journey(max_detour_seconds=0)).json()['result']
    assert zero['status'] == 'no_improvement' and zero['additional_walking_time_s'] == 0


def test_partial_results_and_uncertain_null_recommendation_survive_http(client, service):
    service.shadows.unknown = box(324900, 2786900, 325300, 2787100)
    for u, v in [(0, 1), (1, 0)]:
        for data in service.engines['screening'].router.graph[u][v].values():
            data['exposure_supported'] = False
    r = client.post('/api/routes/compare', json=journey(max_detour_seconds=30)).json()['result']
    assert r['status'] == 'trade_off_uncertain'
    assert r['recommendation'] is None and r['candidate_for_review']
    assert r['baseline']['modelled_sun_time_s'] is None
    assert r['baseline']['unmodelled_path_time_s'] > 0
    assert r['baseline']['sun_time_bounds_s']['lower'] == 0
    assert any(s['unknown_reason'] == 'unmodelled_structure' for s in r['baseline']['fingerprint'])


def test_no_feasible_deadline_is_result_and_bad_deadline_is_error(client):
    payload = journey(arrival_deadline='2026-11-30T12:01:00+04:00')
    r = client.post('/api/routes/compare', json=payload)
    assert r.status_code == 200 and r.json()['result']['status'] == 'no_feasible_arrival'
    payload['arrival_deadline'] = '2026-11-30T11:00:00+04:00'
    r = client.post('/api/routes/compare', json=payload)
    assert r.status_code == 422 and r.json()['error']['code'] == 'invalid_deadline'


def test_outside_endpoint_and_no_path_have_stable_codes(client, service):
    payload = journey(); payload['origin'] = [0, 0]
    r = client.post('/api/routes/compare', json=payload)
    assert r.status_code == 422 and r.json()['error']['code'] == 'out_of_coverage'
    graph = service.engines['screening'].router.graph
    graph.remove_edges_from(list(graph.out_edges(0, keys=True)))
    service.engines['screening'].router.edges = ox.graph_to_gdfs(graph, nodes=False)
    r = client.post('/api/routes/compare', json=journey())
    assert r.status_code == 422 and r.json()['error']['code'] == 'no_path'


def test_busy_does_not_queue_and_lock_releases_after_error(client, service):
    with service.computation():
        r = client.post('/api/routes/compare', json=journey())
    assert r.status_code == 503 and r.json()['error']['code'] == 'engine_busy'
    assert r.headers['Retry-After'] == '2'
    payload = journey(); payload['origin'] = [0, 0]
    assert client.post('/api/routes/compare', json=payload).status_code == 422
    assert client.post('/api/routes/compare', json=journey()).status_code == 200


@pytest.mark.parametrize('bbox', ['1,2,3', '1,2,nan,4', '56,25,55,26', '-181,20,55,26'])
def test_bbox_validation(client, bbox):
    r = client.get('/api/buildings', params={'bbox': bbox})
    assert r.status_code == 422 and r.json()['error']['code'] == 'invalid_bbox'


def test_building_provenance_nulls_and_viewport_filter(client):
    result = client.get('/api/buildings').json()['result']
    assert len(result['features']) == 1
    assert result['features'][0]['properties']['height_m'] is None
    assert result['features'][0]['properties']['height_source'] == 'unknown'
    assert client.get('/api/buildings', params={'bbox': '0,0,1,1'}).json()['result']['features'] == []


def test_shadow_snapshot_geojson_unknown_and_night(client, service):
    service.shadows.unknown = box(325000, 2787000, 325100, 2787050)
    result = client.get('/api/shadows', params={'timestamp': '2026-11-30T12:00:00+04:00'}).json()['result']
    assert result['type'] == 'FeatureCollection'
    assert {f['properties']['role'] for f in result['features']} == {'modelled_shade', 'unknown_building_influence'}
    coordinate = result['features'][0]['geometry']['coordinates'][0][0]
    assert 54 < coordinate[0] < 56 and 24 < coordinate[1] < 26
    service.shadows.night = True
    from shapely.geometry import GeometryCollection
    service.shadows.shade = GeometryCollection()
    service.shadows.unknown = GeometryCollection()
    r = client.get('/api/shadows', params={'timestamp': '2026-11-30T20:00:00+04:00'})
    assert r.status_code == 200 and r.json()['result']['state'] == 'night'
    assert r.json()['result']['features'] == []
    r = client.get('/api/shadows', params={'timestamp': '2026-11-30T12:00:00'})
    assert r.status_code == 422 and r.json()['error']['code'] == 'invalid_timestamp'


def departure_payload():
    a, z = endpoints()
    return dict(origin=a, destination=z, earliest_departure='2026-11-30T12:00:00+04:00',
                arrival_deadline='2026-11-30T12:20:00+04:00', max_wait_seconds=600)


def test_departure_constraints_and_bounded_request_count(client):
    payload = departure_payload()
    r = client.post('/api/departures/optimise', json=payload)
    assert r.status_code == 200
    result = r.json()['result']
    assert result['recommendation']['waiting_time_s'] <= 600
    assert result['recommendation']['arrival'] <= payload['arrival_deadline']
    payload.update(max_wait_seconds=7200, step_seconds=60, arrival_deadline='2026-11-30T16:00:00+04:00')
    r = client.post('/api/departures/optimise', json=payload)
    assert r.status_code == 422 and r.json()['error']['code'] == 'too_many_departures'


def test_cors_and_openapi_contract(client):
    r = client.options('/api/routes/compare', headers={
        'Origin': 'http://localhost:5173', 'Access-Control-Request-Method': 'POST',
        'Access-Control-Request-Headers': 'content-type'})
    assert r.status_code == 200 and r.headers['Access-Control-Allow-Origin'] == 'http://localhost:5173'
    r = client.options('/api/routes/compare', headers={
        'Origin': 'https://unconfigured.example', 'Access-Control-Request-Method': 'POST'})
    assert 'Access-Control-Allow-Origin' not in r.headers
    schema = client.get('/openapi.json').json()
    assert set(schema['paths']) == {'/health', '/api/coverage', '/api/conditions', '/api/buildings', '/api/map-context', '/api/shadows', '/api/routes/compare', '/api/departures/optimise'}
    assert schema['components']['schemas']['RouteRequest']['additionalProperties'] is False


def test_unexpected_failure_is_json_without_traceback(client, service, caplog):
    def broken(request):
        raise RuntimeError('private implementation detail')
    service.compare = broken
    r = client.post('/api/routes/compare', json=journey(), headers={'Origin': 'http://localhost:5173'})
    assert r.status_code == 500 and r.json()['error']['code'] == 'internal_error'
    assert r.json()['request_id'] == r.headers['X-Request-ID']
    assert 'private implementation detail' not in r.text
    assert r.headers['Access-Control-Allow-Origin'] == 'http://localhost:5173'
    assert not service.lock.locked()


def test_offline_context_remains_available_during_calculation(client, service):
    with service.computation():
        r = client.get('/api/map-context')
    assert r.status_code == 200
    assert r.json()['result']['roads']['type'] == 'FeatureCollection'
    assert r.json()['result']['attribution'] == 'Synthetic fixture only'
