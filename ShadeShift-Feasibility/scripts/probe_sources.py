"""Bounded public endpoint diagnostics; save response evidence including failures."""
import urllib.request, urllib.parse, json, datetime, pathlib, time
ROOT=pathlib.Path(__file__).resolve().parents[1]
RAW=ROOT/'data/raw'; RAW.mkdir(parents=True,exist_ok=True)
log_path=ROOT/'outputs/logs/source_probes.json'
LOG=json.loads(log_path.read_text()) if log_path.exists() else []
def fetch(name,url,data=None,timeout=25):
    start=time.perf_counter()
    for previous in reversed(LOG):
        if previous.get('name')==name and previous.get('url')==url and previous.get('status')==200 and (RAW/name).exists() and (RAW/name).stat().st_size==previous.get('bytes'):
            row=dict(previous,cached=True); print(json.dumps(row),flush=True); return row
    try:
        req=urllib.request.Request(url,data=data,headers={'User-Agent':'ShadeShift-Feasibility/0.1 educational audit'})
        with urllib.request.urlopen(req,timeout=timeout) as r:
            body=r.read(); status=r.status; final_url=r.url; content_type=r.headers.get('Content-Type')
        (RAW/name).write_bytes(body)
        row=dict(name=name,url=url,final_url=final_url,content_type=content_type,status=status,bytes=len(body),seconds=time.perf_counter()-start)
    except Exception as e:
        row=dict(name=name,url=url,error=repr(e),seconds=time.perf_counter()-start)
        if hasattr(e,'read'): (RAW/(name+'.error')).write_bytes(e.read())
    row['acquired_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    LOG.append(row); print(json.dumps(row),flush=True)
    (ROOT/'outputs/logs/source_probes.json').write_text(json.dumps(LOG,indent=2))
    return row
if __name__=='__main__':
    query='[out:json][timeout:20];way[building](around:600,25.0715,55.1415);out geom;'
    for i,base in enumerate(['https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter','https://overpass.private.coffee/api/interpreter']):
        row=fetch(f'osm_probe_{i}.json',base+'?'+urllib.parse.urlencode({'data':query}))
        if row.get('status')==200: break
    fetch('gba_readme.md','https://raw.githubusercontent.com/zhu-xlab/GlobalBuildingAtlas/main/README.md')
    fetch('gba_tree.json','https://huggingface.co/api/datasets/zhu-xlab/GBA.LoD1/tree/main/representative')
    fetch('dm.html','https://www.dm.gov.ae/open-data2/')
    fetch('pulse.html','https://www.dubaipulse.gov.ae/')
