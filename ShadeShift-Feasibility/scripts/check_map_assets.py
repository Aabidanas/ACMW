"""Check the built local app and geographic context over real HTTP."""
import json
import pathlib
import re
import httpx

ROOT = pathlib.Path(__file__).resolve().parents[1]
with httpx.Client(base_url='http://127.0.0.1:8000', trust_env=False, timeout=15) as client:
    html = client.get('/')
    assert html.status_code == 200
    paths = re.findall(r'(?:src|href)="(/assets/[^"]+)"', html.text)
    assert paths
    checks = [{'path': '/', 'status': html.status_code}]
    for path in paths:
        response = client.get(path)
        assert response.status_code == 200
        checks.append(dict(path=path, status=response.status_code))
    context = client.get('/api/map-context')
    assert context.status_code == 200
    data = context.json()['result']
    counts = {k: len(data[k]['features']) for k in ['roads', 'water', 'places']}
    assert counts == dict(roads=2140, water=34, places=139)
    report = dict(checks=checks, real_context_counts=counts, context_status=context.status_code)
    (ROOT / 'outputs/reports/map_http_check.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print('Map HTML, built assets and real geographic context: passed')
