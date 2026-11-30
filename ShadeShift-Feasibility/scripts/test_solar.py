import datetime,json,pathlib
from zoneinfo import ZoneInfo
from astral import Observer
from astral.sun import elevation,azimuth,sun
ROOT=pathlib.Path(__file__).resolve().parents[1]
o=Observer(25.0715,55.1415); tz=ZoneInfo('Asia/Dubai'); rows=[]; events=[]
for date in ['2026-11-30','2026-12-01','2026-06-21']:
    d=datetime.date.fromisoformat(date); s=sun(o,date=d,tzinfo=tz)
    events.append({k:v.isoformat() for k,v in s.items()})
    times=[datetime.datetime.combine(d,datetime.time(h),tz) for h in [9,12,15,17]]
    times.extend([s['sunrise']-datetime.timedelta(minutes=10),s['noon'],s['sunset']+datetime.timedelta(minutes=10)])
    for t in times:
        el=elevation(o,t); az=azimuth(o,t)
        import math
        rows.append(dict(time=t.isoformat(),elevation_deg=el,azimuth_deg=az,shadow_bearing_deg=(az+180)%360,shadow_20m_m=20/math.tan(math.radians(el)) if el>=10 else None,supported_daylight=el>=10))
assert all(r['shadow_20m_m'] is None or r['shadow_20m_m']>0 for r in rows)
assert all(r['elevation_deg']<0 for r in rows if r['time'][11:13] in ('06','05','19'))
assert abs(rows[5]['azimuth_deg']-180)<1
assert rows[15]['elevation_deg']>rows[1]['elevation_deg']
assert all(rows[i]['elevation_deg']<0 for i in [4,6,11,13,18,20])
(ROOT/'outputs/reports/solar.json').write_text(json.dumps(dict(results=rows,events=events),indent=2))
print(json.dumps(rows,indent=2))
