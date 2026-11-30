"""Arrival-deadline-aware bounded departure search with an explicit waiting penalty."""
import datetime,math,time
from .solar import timestamp,SunlightError
from .routing import RoutingError

def optimise_departure(engine,origin,destination,earliest_departure,arrival_deadline,latest_departure=None,max_detour_seconds=120,max_wait_seconds=1800,step_seconds=300,waiting_penalty=.25):
    start=time.perf_counter();earliest=timestamp(earliest_departure);deadline=timestamp(arrival_deadline)
    if deadline<=earliest:raise SunlightError('invalid_departure_window','Arrival deadline must follow earliest departure')
    if not math.isfinite(max_wait_seconds) or not 0<=max_wait_seconds<=7200:raise SunlightError('invalid_wait_budget','Waiting budget must be 0–7200 seconds')
    if not isinstance(step_seconds,int) or not 60<=step_seconds<=900:raise SunlightError('invalid_departure_step','Departure step must be 60–900 seconds')
    if not math.isfinite(waiting_penalty) or waiting_penalty<0:raise SunlightError('invalid_waiting_penalty','Waiting penalty must be finite and nonnegative')
    user_latest=timestamp(latest_departure) if latest_departure is not None else deadline
    if user_latest<earliest:raise SunlightError('invalid_departure_window','Latest departure precedes earliest departure')
    latest=min(user_latest,deadline,earliest+datetime.timedelta(seconds=max_wait_seconds))
    times=[];current=earliest
    while current<=latest:
        times.append(current);current+=datetime.timedelta(seconds=step_seconds)
    if times[-1]<latest:times.append(latest)
    if len(times)>25:raise SunlightError('too_many_departures','At most 25 departure candidates; increase step or reduce the waiting window')
    evaluated=[];earliest_baseline=None;best=None;access={}
    for dt in times:
        try:
            result=engine.compare(origin,destination,dt,max_detour_seconds,deadline)
            access={key:result[key] for key in ("origin_access_point","destination_access_point") if key in result}
            if dt==earliest:earliest_baseline=result.get('baseline')
            route=result.get('recommendation') or result.get('candidate_for_review')
            if route is None:evaluated.append(dict(departure=dt.isoformat(),status=result['status']));continue
            wait=(dt-earliest).total_seconds();bounds=route['sun_time_bounds_s'];objective=bounds['upper']+waiting_penalty*wait
            row=dict(departure=dt.isoformat(),arrival=route['arrival'],status=result['status'],waiting_time_s=wait,walking_time_s=route['walking_time_s'],modelled_sun_time_s=route['modelled_sun_time_s'],sun_time_bounds_s=bounds,comparison_certainty=result.get('comparison_certainty'),objective=objective,objective_lower=bounds['lower']+waiting_penalty*wait)
            evaluated.append(row)
            if best is None or (objective,wait,route['walking_time_s'])<(best['objective'],best['waiting_time_s'],best['route']['walking_time_s']):best=dict(**row,route=route,same_departure_baseline=result['baseline'],route_sun_reduction_s=result['modelled_sun_reduction_s'])
        except (SunlightError,RoutingError) as e:evaluated.append(dict(departure=dt.isoformat(),status=getattr(e,'code','unsupported_route'),reason=str(e)))
    reduction=None
    if best and earliest_baseline and earliest_baseline.get('modelled_sun_time_s') is not None and best['route'].get('modelled_sun_time_s') is not None:reduction=earliest_baseline['modelled_sun_time_s']-best['route']['modelled_sun_time_s']
    uncertain=bool(best and (best['route']['unknown_time_s']>1e-6 or best['comparison_certainty']=='overlapping_model_conditioned_bounds'))
    if best and best['waiting_time_s']>0 and any(row.get('objective_lower',float('inf'))<=best['objective'] for row in evaluated if row['departure']!=best['departure']):uncertain=True
    return dict(**access,status=('departure_trade_off_uncertain' if uncertain else 'recommendation_found') if best else 'no_feasible_departure',earliest_departure=earliest.isoformat(),arrival_deadline=deadline.isoformat(),latest_evaluated_departure=latest.isoformat(),max_wait_seconds=max_wait_seconds,max_detour_seconds=max_detour_seconds,step_seconds=step_seconds,waiting_penalty=waiting_penalty,objective_definition='sun_time_bounds_s.upper + waiting_penalty * waiting_time_s',recommendation=None if uncertain else best,candidate_for_review=best if uncertain else None,earliest_shortest_baseline=earliest_baseline,modelled_sun_reduction_vs_earliest_shortest_s=reduction,departures=evaluated,search_scope='bounded evaluated departures/candidates; model-conditioned uncertainty remains explicit',runtime_s=time.perf_counter()-start)
