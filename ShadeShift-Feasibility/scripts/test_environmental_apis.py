from probe_sources import fetch,ROOT
import json,urllib.parse
common=dict(latitude=25.19,longitude=55.267,timezone='Asia/Dubai',forecast_days=2)
calls=[('weather.json','https://api.open-meteo.com/v1/forecast',dict(**common,hourly='temperature_2m,relative_humidity_2m,wind_speed_10m,wind_direction_10m',daily='uv_index_max')),
('air_quality.json','https://air-quality-api.open-meteo.com/v1/air-quality',dict(**common,hourly='dust,pm10,pm2_5,us_aqi,european_aqi,uv_index',domains='cams_global'))]
out=[]
for name,url,params in calls:
    row=fetch(name,url+'?'+urllib.parse.urlencode(params))
    if row.get('status')==200:
        try:
            d=json.loads((ROOT/'data/raw'/name).read_text(encoding='utf-8'))
            row['summary']={k:v for k,v in d.items() if k not in ('hourly','daily')}
            row['summary']['hourly_records']=len(d.get('hourly',{}).get('time',[]))
            row['summary']['first_hour']={k:v[0] for k,v in d.get('hourly',{}).items()}
            row['summary']['last_timestamp']=d.get('hourly',{}).get('time',[None])[-1]
            row['summary']['non_null_counts']={k:sum(x is not None for x in v) for k,v in d.get('hourly',{}).items()}
            row['summary']['daily']=d.get('daily')
        except Exception as e: row['parse_error']=repr(e)
    out.append(row)
(ROOT/'outputs/reports/environment.json').write_text(json.dumps(out,indent=2))
