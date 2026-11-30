"""Re-run the same 27 real checks without overwriting the earlier baseline evidence."""
import pathlib,sys,json,time,collections
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shadeshift_data.routing_engine import SunlightRouter
from shadeshift_data.departure_optimizer import optimise_departure
from shadeshift_data.routing import RoutingError
from shadeshift_data.solar import SunlightError,timestamp
from scripts.model import write_json
R=ROOT/'outputs/reports';engine=SunlightRouter(ROOT/'data/processed/district');start=time.perf_counter()
old=json.loads((R/'sunlight_engine_scenarios.json').read_text(encoding='utf-8'))
ground=json.loads((R/'sunlight_engine_ground_scenarios.json').read_text(encoding='utf-8'))['scenarios']
requests=[dict(origin=x['origin'],destination=x['destination'],departure=x['departure'],old_status=x['status']) for x in old+ground]
records=[];first_partial=None
for i,request in enumerate(requests):
    row=dict(**request,index=i)
    try:
        result=engine.compare(request['origin']['coordinate'],request['destination']['coordinate'],request['departure'],120)
        best=result['best_evaluated_candidate'];base=result['baseline']
        row.update({k:result.get(k) for k in ['status','comparison_certainty','candidate_count','additional_walking_time_s','sun_reduction_bounds_s','minimum_conditional_sun_reduction_s','modelled_sun_reduction_s','runtime_s']})
        fields=['walking_time_s','modelled_shade_time_s','partial_modelled_unshaded_time_s','unknown_time_s','height_unknown_time_s','unmodelled_path_time_s','modelled_path_fraction','sun_time_bounds_s','sidewalk_alignment_unverified_time_s']
        row['baseline']={k:base[k] for k in fields};row['best_evaluated']={k:best[k] for k in fields}
        for candidate in result['candidates']:
            assert candidate['walking_time_s']<=base['walking_time_s']+120+1e-6
            assert 0<=candidate['sun_time_bounds_s']['lower']<=candidate['sun_time_bounds_s']['upper']<=candidate['walking_time_s']+1e-6
            assert abs(sum(x['duration_s'] for x in candidate['fingerprint'])-candidate['walking_time_s'])<1e-5
        if result['status']=='improvement_found':assert result['minimum_conditional_sun_reduction_s']>1
        if result['status']=='trade_off_uncertain':assert result['recommendation'] is None
        if request['old_status']=='exposure_unavailable' and first_partial is None:
            first_partial=result;write_json(R/'partial_exposure_example.json',result)
    except (RoutingError,SunlightError) as e:row.update(status=getattr(e,'code','unsupported_route'),reason=str(e))
    records.append(row);write_json(R/'partial_exposure_scenarios.json',records);print('Scenario',i+1,row['status'],flush=True)
dep=optimise_departure(engine,[55.2614374,25.1910917],[55.2668184,25.1927499],'2026-11-30T11:50:00+04:00','2026-11-30T12:20:00+04:00',max_wait_seconds=600)
plan=dep.get('recommendation') or dep.get('candidate_for_review')
if plan:
    assert plan['waiting_time_s']<=600 and timestamp(plan['arrival'])<=timestamp(dep['arrival_deadline'])
    assert plan['route']['walking_time_s']<=plan['same_departure_baseline']['walking_time_s']+120+1e-6
write_json(R/'partial_departure_example.json',dep)
recovered=[r for r in records if r['old_status']=='exposure_unavailable' and 'baseline' in r]
summary=dict(scenarios=len(records),outcomes=dict(collections.Counter(r['status'] for r in records)),old_exposure_unavailable=sum(r['old_status']=='exposure_unavailable' for r in records),recovered_with_partial_results=len(recovered),source_backed_verified_deck_heights=engine.structure_review['verified_elevations_applied'],structure_review=engine.structure_review,departure_status=dep['status'],runtime_s=time.perf_counter()-start,shadow_cache_stats=engine.shadows.stats)
write_json(R/'partial_exposure_evaluation.json',summary);print(json.dumps(summary,indent=2),flush=True)
