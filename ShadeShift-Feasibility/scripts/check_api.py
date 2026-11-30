"""Real local-data API smoke check; no external network or geographic acquisition."""
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from fastapi.testclient import TestClient
from backend.app import create_app
from scripts.model import write_json
from shadeshift_data.solar import timestamp

R = ROOT / 'outputs/reports'
checks = []
started = time.perf_counter()
app = create_app()

with TestClient(app) as client:
    startup = time.perf_counter() - started
    def check(name, method, path, expected=200, **kwargs):
        start = time.perf_counter()
        response = client.request(method, path, **kwargs)
        assert response.status_code == expected, (name, response.status_code, response.text[:500])
        data = response.json()
        json.dumps(data, allow_nan=False)
        assert response.headers['X-Request-ID'] == data.get('request_id', response.headers['X-Request-ID'])
        checks.append(dict(name=name, http_status=response.status_code, elapsed_s=time.perf_counter()-start,
                           result_status=data.get('result', {}).get('status', data.get('error', {}).get('code'))))
        print(name, response.status_code, flush=True)
        return data

    check('health', 'GET', '/health')
    coverage = check('coverage', 'GET', '/api/coverage')
    assert coverage['result']['metadata']['district_boundary'].startswith('OSM relation 18471755')
    buildings = check('district buildings', 'GET', '/api/buildings')['result']
    assert len(buildings['features']) >= 900
    assert any(f['properties']['height_source'] == 'unknown' for f in buildings['features'])
    assert any(f['properties']['height_source'] == 'global_building_atlas' for f in buildings['features'])
    shadow = check('daylight shadow', 'GET', '/api/shadows', params={'timestamp': '2026-11-30T12:00:00+04:00'})
    assert shadow['result']['state'] == 'supported_daylight'
    assert {f['properties']['role'] for f in shadow['result']['features']} == {'modelled_shade', 'unknown_building_influence'}
    write_json(R / 'api_shadow_example.json', shadow)
    night = check('night shadow', 'GET', '/api/shadows', params={'timestamp': '2026-11-30T20:00:00+04:00'})
    assert night['result']['state'] == 'night' and night['result']['features'] == []
    check('low sun', 'GET', '/api/shadows', expected=422, params={'timestamp': '2026-11-30T17:00:00+04:00'})
    check('naive timestamp', 'GET', '/api/shadows', expected=422, params={'timestamp': '2026-11-30T12:00:00'})

    previous = json.loads((R / 'partial_exposure_scenarios.json').read_text(encoding='utf-8'))
    row = min((r for r in previous if r['old_status'] == 'exposure_unavailable'), key=lambda r:r['baseline']['walking_time_s'])
    body = dict(origin=row['origin']['coordinate'], destination=row['destination']['coordinate'],
                departure=row['departure'], max_detour_seconds=120)
    route = check('formerly unsupported journey', 'POST', '/api/routes/compare', json=body)
    result = route['result']
    assert result['baseline']['unmodelled_path_time_s'] > 0
    assert result['baseline']['modelled_sun_time_s'] is None
    assert result['status'] == row['status']
    for candidate in result['candidates']:
        assert candidate['walking_time_s'] <= result['baseline']['walking_time_s'] + 120 + 1e-6
        assert abs(sum(s['duration_s'] for s in candidate['fingerprint'])-candidate['walking_time_s']) < 1e-5
    if result['status'] == 'trade_off_uncertain':
        assert result['recommendation'] is None and result['candidate_for_review']
    write_json(R / 'api_route_example.json', route)
    check('outside district', 'POST', '/api/routes/compare', expected=422, json=dict(body, origin=[0, 0]))
    deadline = check('infeasible arrival', 'POST', '/api/routes/compare', json=dict(body, arrival_deadline=body['departure']))
    assert deadline['result']['status'] == 'no_feasible_arrival'
    check('invalid request budget', 'POST', '/api/routes/compare', expected=422, json=dict(body, max_detour_seconds=-1))

    departure = check('bounded departure', 'POST', '/api/departures/optimise', json=dict(
        origin=[55.2614374, 25.1910917], destination=[55.2668184, 25.1927499],
        earliest_departure='2026-11-30T11:50:00+04:00', arrival_deadline='2026-11-30T12:20:00+04:00', max_wait_seconds=600))
    result = departure['result']
    plan = result.get('recommendation') or result.get('candidate_for_review')
    assert plan is not None and plan['waiting_time_s'] <= 600
    assert timestamp(plan['arrival']) <= timestamp(result['arrival_deadline'])
    assert plan['route']['walking_time_s'] <= plan['same_departure_baseline']['walking_time_s'] + 120 + 1e-6
    write_json(R / 'api_departure_example.json', departure)
    schema = check('OpenAPI schema', 'GET', '/openapi.json')
    write_json(R / 'api_openapi.json', schema)
    summary = dict(checks=checks, startup_s=startup, total_s=time.perf_counter()-started,
                   building_features=len(buildings['features']), dataset_id=app.state.service.dataset_id,
                   actual_route=dict(origin=row['origin'], destination=row['destination'], departure=row['departure']),
                   shadow_cache_stats=app.state.service.shadows.stats)
    write_json(R / 'api_smoke_check.json', summary)
    print(json.dumps(summary, indent=2), flush=True)
