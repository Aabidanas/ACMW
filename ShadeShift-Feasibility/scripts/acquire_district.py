"""Bounded, serial, cached main-API tiles; adaptive split on the 50k-node limit."""
import json,time,pathlib,xml.etree.ElementTree as ET,sqlite3
from probe_sources import fetch,ROOT,RAW
from model import write_json
info=json.loads((ROOT/'outputs/reports/district_boundary.json').read_text(encoding='utf-8'))
requests=[];success=list(info['cached_source_files'])
def acquire(tile,depth=0):
    row=fetch(tile['file'],'https://api.openstreetmap.org/api/0.6/map?bbox='+','.join(map(str,tile['bbox'])),timeout=45)
    requests.append(row)
    if row.get('status')==200:
        try:
            for event,el in ET.iterparse(RAW/tile['file'],events=['start']):
                if el.tag!='osm':raise ValueError('Not OSM XML')
                break
            success.append(tile);return
        except Exception as e:row['validation_error']=str(e)
    err=(RAW/(tile['file']+'.error')).read_text(errors='replace') if (RAW/(tile['file']+'.error')).exists() else ''
    if 'too many nodes' in err.lower() and depth<3:
        w,s,e,n=tile['bbox'];mx=(w+e)/2;my=(s+n)/2
        for i,bbox in enumerate([[w,s,mx,my],[w,my,mx,n],[mx,s,e,my],[mx,my,e,n]]):
            time.sleep(1);acquire(dict(file=tile['file'].replace('.osm',f'_{i}.osm'),bbox=bbox,cached=False),depth+1)
    else:
        write_json(ROOT/'outputs/reports/district_acquisition.json',dict(status='incomplete',requests=requests,successful_tiles=success,failed_tile=tile))
        raise RuntimeError(f'Failed tile {tile["file"]}: {row}')
for tile in info['new_tiles']:
    acquire(tile);time.sleep(1)
write_json(ROOT/'outputs/reports/district_acquisition.json',dict(status='downloaded',requests=requests,successful_tiles=success))
# Deduplicate source elements on (type,id); newer OSM versions win, never arbitrary geometry unions.
db=sqlite3.connect(RAW/'district_merge.sqlite')
db.execute('CREATE TABLE IF NOT EXISTS elements (kind TEXT,id INTEGER,version INTEGER,xml BLOB,PRIMARY KEY(kind,id))')
db.execute('CREATE TABLE IF NOT EXISTS imported (name TEXT PRIMARY KEY,size INTEGER)')
for tile in success:
    path=RAW/tile['file'];size=path.stat().st_size
    if db.execute('SELECT 1 FROM imported WHERE name=? AND size=?',(path.name,size)).fetchone():continue
    batch=[];depth=0
    for event,el in ET.iterparse(path,events=['start','end']):
        if event=='start':depth+=1;continue
        if depth==2 and el.tag in ('node','way','relation'):
            batch.append((el.tag,int(el.attrib['id']),int(el.attrib.get('version',0)),ET.tostring(el,encoding='utf-8')));el.clear()
            if len(batch)>=2000:
                db.executemany('INSERT INTO elements VALUES (?,?,?,?) ON CONFLICT(kind,id) DO UPDATE SET version=excluded.version,xml=excluded.xml WHERE excluded.version>elements.version',batch);batch=[]
        depth-=1
    db.executemany('INSERT INTO elements VALUES (?,?,?,?) ON CONFLICT(kind,id) DO UPDATE SET version=excluded.version,xml=excluded.xml WHERE excluded.version>elements.version',batch)
    db.execute('INSERT OR REPLACE INTO imported VALUES (?,?)',(path.name,size));db.commit();print('Merged',path.name,flush=True)
with (RAW/'business_bay_district.osm').open('wb') as stream:
    stream.write(b'<?xml version="1.0" encoding="UTF-8"?><osm version="0.6" generator="ShadeShift district merge">\n')
    for kind in ['node','way','relation']:
        for (xml,) in db.execute('SELECT xml FROM elements WHERE kind=? ORDER BY id',(kind,)):stream.write(xml+b'\n')
    stream.write(b'</osm>')
counts=dict(db.execute('SELECT kind,count(*) FROM elements GROUP BY kind'));db.close()
write_json(ROOT/'outputs/reports/district_acquisition.json',dict(status='complete',requests=requests,successful_tiles=success,element_counts=counts,merged_file='data/raw/business_bay_district.osm'))
print('Acquisition and merge complete',counts,flush=True)
