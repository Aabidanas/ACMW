"""Executed real-data scenarios, including failures, sensitivity and departure constraints."""
import pathlib,sys,json,time,statistics,datetime
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shadeshift_data.routing_engine import SunlightRouter
from shadeshift_data.departure_optimizer import optimise_departure
from shadeshift_data.solar import SunlightError,timestamp
from shadeshift_data.routing import RoutingError
from scripts.model import write_json
R=ROOT/'outputs/reports';start=time.perf_counter();engine=SunlightRouter(ROOT/'data/processed/district')
source=json.loads((R/'district_evaluation.json').read_text(encoding='utf-8'));screen=[r for r in source['routing_results'] if r['mode']=='screening']
pairs=[dict(origin=dict(name='Metro landside bus-stop access point',coordinate=[55.2614374,25.1910917]),destination=dict(name='Choithrams access point',coordinate=[55.2668184,25.1927499]))]
pairs.extend(screen[i] for i in [0,3,6,9,12,15,17] if i<len(screen));records=[];examples=[]
for index,pair in enumerate(pairs):
    for hour in [10,12,14]:
        dt=f'2026-11-30T{hour:02d}:00:00+04:00';row=dict(pair_index=index,origin=pair['origin'],destination=pair['destination'],departure=dt,max_detour_seconds=120)
        try:
            result=engine.compare(pair['origin']['coordinate'],pair['destination']['coordinate'],dt,120)
            row.update({k:result.get(k) for k in ['status','candidate_count','additional_walking_time_s','modelled_sun_reduction_s','modelled_sun_reduction_pct','route_overlap_fraction','runtime_s','reason']})
            row['baseline']={k:result['baseline'].get(k) for k in ['distance_m','walking_time_s','modelled_sun_time_s','modelled_shade_time_s','unknown_time_s','unmodelled_path_time_s']}
            recommendation=result.get('recommendation')
            if recommendation:
                row['recommendation']={k:recommendation.get(k) for k in ['distance_m','walking_time_s','modelled_sun_time_s','modelled_shade_time_s','unknown_time_s','longest_modelled_unshaded_s','arrival','height_provenance_near_route']}
                assert recommendation['walking_time_s']<=result['baseline']['walking_time_s']+120+1e-6
                assert recommendation['modelled_sun_time_s']<=result['baseline']['modelled_sun_time_s']+1e-6
                assert abs(sum(x['duration_s'] for x in recommendation['fingerprint'])-recommendation['walking_time_s'])<1e-5
            if index==0 and hour==12:write_json(R/'sunlight_engine_example.json',result);examples.append(result)
        except (SunlightError,RoutingError) as e:row.update(status=getattr(e,'code','unsupported_route'),reason=str(e))
        records.append(row);write_json(R/'sunlight_engine_scenarios.json',records);print('Scenario',len(records),row['status'],flush=True)
departure=optimise_departure(engine,pairs[0]['origin']['coordinate'],pairs[0]['destination']['coordinate'],'2026-11-30T11:50:00+04:00','2026-11-30T12:20:00+04:00',max_wait_seconds=600,step_seconds=300)
if departure['recommendation']:
    chosen=departure['recommendation'];assert chosen['waiting_time_s']<=600+1e-6
    assert timestamp(chosen['arrival'])<=timestamp(departure['arrival_deadline'])
    assert chosen['route']['walking_time_s']<=chosen['same_departure_baseline']['walking_time_s']+120+1e-6
write_json(R/'departure_engine_example.json',departure)
sensitivity=[]
for scenario in ['central','lower','upper']:
    r=engine.compare(pairs[0]['origin']['coordinate'],pairs[0]['destination']['coordinate'],'2026-11-30T12:00:00+04:00',120,scenario=scenario)
    sensitivity.append(dict(scenario=scenario,status=r['status'],modelled_sun_reduction_s=r.get('modelled_sun_reduction_s'),additional_walking_time_s=r.get('additional_walking_time_s'),recommended_geometry=r.get('recommendation',{}).get('geometry')))
write_json(R/'sunlight_engine_sensitivity.json',sensitivity)
edge_cases=[]
for label,dt,budget in [('winter_low_sun','2026-11-30T17:00:00+04:00',120),('night','2026-11-30T20:00:00+04:00',120),('zero_detour','2026-11-30T12:00:00+04:00',0)]:
    try:
        r=engine.compare(pairs[0]['origin']['coordinate'],pairs[0]['destination']['coordinate'],dt,budget);edge_cases.append(dict(case=label,status=r['status'],additional_walking_time_s=r.get('additional_walking_time_s'),sun_reduction_s=r.get('modelled_sun_reduction_s')))
    except (SunlightError,RoutingError) as e:edge_cases.append(dict(case=label,status=getattr(e,'code','unsupported_route'),reason=str(e)))
valid=[r for r in records if r['status'] in ('improvement_found','no_improvement')]
latencies=[r['runtime_s'] for r in records if r.get('runtime_s') is not None]
summary=dict(dataset_id=engine.shadows.dataset_id,real_scenarios=len(records),computable_scenarios=len(valid),improvements=sum(r['status']=='improvement_found' for r in valid),no_improvement=sum(r['status']=='no_improvement' for r in valid),unsupported_scenarios=len(records)-len(valid),mean_sun_reduction_s=statistics.mean(r['modelled_sun_reduction_s'] for r in valid) if valid else None,median_sun_reduction_s=statistics.median(r['modelled_sun_reduction_s'] for r in valid) if valid else None,mean_extra_walk_s=statistics.mean(r['additional_walking_time_s'] for r in valid) if valid else None,median_latency_s=statistics.median(latencies) if latencies else None,max_latency_s=max(latencies) if latencies else None,shadow_cache_stats=engine.shadows.stats,edge_cases=edge_cases,total_runtime_s=time.perf_counter()-start)
write_json(R/'sunlight_engine_evaluation.json',summary);print(json.dumps(summary,indent=2),flush=True)
