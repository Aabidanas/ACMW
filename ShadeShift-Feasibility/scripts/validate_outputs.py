"""Check exported route invariants and quantify sensitivity, without geographic fabrication."""
import json,pathlib,hashlib,datetime,importlib.metadata as meta
ROOT=pathlib.Path(__file__).resolve().parents[1]; REPORT=ROOT/'outputs/reports'
focused=json.loads((REPORT/'focused_proof.json').read_text())
valid=[r for r in focused['results'] if 'baseline' in r]
checks=0
for r in valid:
    b=r['baseline'];a=r['best_evaluated']
    assert a['walk_s']<=b['walk_s']+120+1e-6
    assert a['sun_s']<=b['sun_s']+1e-6
    assert 0<=r['overlap']<=1+1e-6
    for x in [b,a,r['balanced']]:
        assert abs(x['shade_s']+x['sun_s']-x['walk_s'])<1e-6
        assert -1e-6<=x['longest_sun_s']<=x['sun_s']+1e-6
        assert abs(x['length_m']/1.3-x['walk_s'])<1e-6
        checks+=3
    checks+=3
groups={}
for r in valid:groups.setdefault((r['hour'],r['destination']['osm_node']),{})[r['scenario']]=r
sens=[]
for key,g in groups.items():
    if not all(k in g for k in ['combined','low','high']):continue
    ref=g['combined'];lo=g['low'];hi=g['high']
    sens.append(dict(hour=key[0],destination=ref['destination']['name'],path_changed_low=ref['best_evaluated']['path']!=lo['best_evaluated']['path'],path_changed_high=ref['best_evaluated']['path']!=hi['best_evaluated']['path'],parent_policy_changes_path=ref['best_evaluated']['path']!=g['include_parent']['best_evaluated']['path'],low_sun_s=lo['best_evaluated']['sun_s'],base_sun_s=ref['best_evaluated']['sun_s'],high_sun_s=hi['best_evaluated']['sun_s'],osm_only_sun_s=g['osm_only']['best_evaluated']['sun_s']))
result=dict(status='passed',route_scenario_cases=len(valid),assertions=checks,sensitivity=sens)
(REPORT/'validation.json').write_text(json.dumps(result,indent=2))
manifest=[]
base_urls={
'gba_dubai_heights.json':'https://huggingface.co/datasets/zhu-xlab/GBA.LoD1/resolve/main/LoD1/africa/e055_n30_e060_n25.json',
'gba_dubai_odbl.geojson':'https://huggingface.co/datasets/zhu-xlab/GBA.ODbLPolygon/resolve/main/africa/e055_n30_e060_n25.geojson',
'gba_dubai_polygon.geojson':'https://huggingface.co/datasets/zhu-xlab/GBA.LoD1/resolve/main/Polygon/africa/e055_n30_e060_n25.geojson',
'jlt_overture.geojson':'Official overturemaps CLI, release 2026-11-18.0, bbox 55.1296,25.0607,55.1534,25.0823'}
areas=json.loads((ROOT/'data/raw/study_areas.json').read_text())
for name,a in areas.items():base_urls[name+'.osm']='https://api.openstreetmap.org/api/0.6/map?bbox='+','.join(map(str,a['bbox']))
logs=json.loads((ROOT/'outputs/logs/source_probes.json').read_text())
for r in logs:
    if r.get('status')==200:base_urls[r['name']]=r['url']
for f in sorted((ROOT/'data/raw').glob('*')):
    if not f.is_file():continue
    h=hashlib.sha256()
    with f.open('rb') as stream:
        for block in iter(lambda:stream.read(4*1024*1024),b''):h.update(block)
    manifest.append(dict(file=str(f.relative_to(ROOT)),bytes=f.stat().st_size,sha256=h.hexdigest(),filesystem_mtime_utc=datetime.datetime.fromtimestamp(f.stat().st_mtime,datetime.timezone.utc).isoformat(),source=base_urls.get(f.name,'See acquisition scripts / source_probes.json; merged files derive from retained raw inputs')))
(REPORT/'raw_manifest.json').write_text(json.dumps(manifest,indent=2))
licenses=[]
for package in ['osmnx','geopandas','shapely','pyproj','networkx','astral','numpy','pandas','matplotlib','pytest','overturemaps']:
    d=meta.metadata(package);licenses.append(dict(package=package,version=meta.version(package),license=d.get('License'),license_expression=d.get('License-Expression'),classifiers=[x for x in d.get_all('Classifier',[]) if x.startswith('License')]))
(REPORT/'dependency_licenses.json').write_text(json.dumps(licenses,indent=2))
print(json.dumps(result,indent=2))
