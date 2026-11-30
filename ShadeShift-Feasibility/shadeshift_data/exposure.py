"""Ordered, time-dependent route exposure; unknown is never treated as observed sunlight."""
import datetime,math
from shapely.geometry import Point
from shapely.ops import substring
from .solar import timestamp

def intervals(line,geometry):
    intersection=line.intersection(geometry);parts=[intersection] if intersection.geom_type=='LineString' else list(getattr(intersection,'geoms',[]));result=[]
    for part in parts:
        if part.geom_type!='LineString' or part.is_empty:continue
        a=line.project(Point(part.coords[0]));b=line.project(Point(part.coords[-1]));result.append((min(a,b),max(a,b)))
    return result

def split_categories(line,state):
    if state['state']=='night':return [('night',line.length)]
    shaded=intervals(line,state['shade']);unknown=intervals(line,state['unknown']);bounds=sorted({0.,line.length,*[p for pair in shaded+unknown for p in pair]})
    result=[]
    for a,b in zip(bounds,bounds[1:]):
        if b-a<=1e-7:continue
        midpoint=(a+b)/2
        category='shade' if any(s-1e-7<=midpoint<=e+1e-7 for s,e in shaded) else 'unknown' if any(s-1e-7<=midpoint<=e+1e-7 for s,e in unknown) else 'sun'
        result.append((category,b-a))
    return result

def evaluate_steps(steps,departure,shadow_engine,speed=1.3,chunk_seconds=30,scenario='central'):
    departure=timestamp(departure);elapsed=0.;segments=[];unmodelled=0.;height_unknown=0.;alignment_unknown=0.
    def append(category,length,edge_flags,reason=None,way_ids=None):
        nonlocal elapsed
        duration=length/speed
        # Retain an ordered fingerprint across edge/time boundaries, with exact distance/time sums.
        if segments and segments[-1]['category']==category and segments[-1]['quality_flags']==edge_flags and segments[-1].get('unknown_reason')==reason and segments[-1].get('way_ids')==way_ids:
            segments[-1]['duration_s']+=duration;segments[-1]['length_m']+=length
        else:segments.append(dict(category=category,start_s=elapsed,duration_s=duration,length_m=length,quality_flags=edge_flags,unknown_reason=reason,way_ids=way_ids))
        elapsed+=duration
    for edge in steps:
        line=edge['geometry'];flags=edge.get('quality_flags',[])
        if isinstance(flags,str):
            import json
            flags=json.loads(flags)
        supported=edge.get('exposure_supported') in (True,'True','true',1)
        way_ids=edge.get('osmid',[]);way_ids=way_ids if isinstance(way_ids,list) else [way_ids]
        if 'road_centreline_sidewalk_alignment_unverified' in flags:alignment_unknown+=line.length/speed
        count=max(1,math.ceil(line.length/(speed*chunk_seconds)))
        for i in range(count):
            part=substring(line,line.length*i/count,line.length*(i+1)/count)
            sample_time=departure+datetime.timedelta(seconds=elapsed+part.length/(2*speed))
            if not supported:
                solar=shadow_engine.check_time(sample_time) if hasattr(shadow_engine,'check_time') else shadow_engine.state(sample_time,scenario)
                if solar['state']=='night':append('night',part.length,flags,way_ids=way_ids)
                else:unmodelled+=part.length/speed;append('unknown',part.length,flags,'unmodelled_structure',way_ids)
                continue
            receiver=float(edge.get('receiver_elevation_m',0))
            state=shadow_engine.state(sample_time,scenario,receiver_elevation_m=receiver) if receiver else shadow_engine.state(sample_time,scenario)
            for category,length in split_categories(part,state):
                if category=='unknown':height_unknown+=length/speed
                append(category,length,flags,'unresolved_building_influence' if category=='unknown' else None,way_ids)
    totals={k:sum(x['duration_s'] for x in segments if x['category']==k) for k in ['sun','shade','unknown','night']}
    longest_proxy=current_proxy=longest_sun=current_sun=0.
    for s in segments:
        current_proxy=current_proxy+s['duration_s'] if s['category'] in ('sun','unknown') else 0
        current_sun=current_sun+s['duration_s'] if s['category']=='sun' else 0
        longest_proxy=max(longest_proxy,current_proxy);longest_sun=max(longest_sun,current_sun)
    length=sum(edge['geometry'].length for edge in steps)
    assert abs(sum(totals.values())-length/speed)<1e-5
    return dict(walking_time_s=length/speed,distance_m=length,arrival=(departure+datetime.timedelta(seconds=length/speed)).isoformat(),modelled_sun_time_s=totals['sun']+height_unknown if unmodelled<1e-6 else None,partial_modelled_unshaded_time_s=totals['sun']+height_unknown,modelled_shade_time_s=totals['shade'],sun_outside_unknown_envelope_s=totals['sun'],unknown_time_s=totals['unknown'],height_unknown_time_s=height_unknown,night_time_s=totals['night'],unmodelled_path_time_s=unmodelled,sidewalk_alignment_unverified_time_s=alignment_unknown,modelled_path_fraction=1-unmodelled/(length/speed),sun_time_bounds_s=dict(lower=totals['sun'],upper=totals['sun']+totals['unknown']),bound_assumptions='Conditional on mapped route geometry and known-building model; unresolved structures/heights can have 0–100% direct-sun time. Not a statistical confidence interval or field-accuracy guarantee.',longest_modelled_unshaded_s=longest_proxy if unmodelled<1e-6 else None,longest_possible_unshaded_s=longest_proxy,longest_sun_outside_unknown_envelope_s=longest_sun,fingerprint=segments,exposure_supported=unmodelled<1e-6,exposure_status='complete_geometry_model' if unmodelled<1e-6 else 'partial_exposure')
