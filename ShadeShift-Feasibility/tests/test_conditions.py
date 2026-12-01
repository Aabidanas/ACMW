"""Forecast transport/cache tests use synthetic values, never claim real weather."""
import datetime as dt
import copy
import requests
import pytest
from backend.conditions import ConditionsService, DUBAI, normalise_conditions

NOW=dt.datetime(2026,12,1,12,10,tzinfo=DUBAI)

def payload():
    return dict(timezone='Asia/Dubai',current=dict(time='2026-12-01T12:00',cloud_cover=32,is_day=1),
                daily=dict(time=['2026-12-01'],uv_index_max=[5.3]))

def test_daily_uv_and_current_cloud_cover_have_distinct_times_and_meanings():
    r=normalise_conditions(payload(),NOW)
    assert r['uv_index_max']==5.3 and r['uv_kind']=='daily_max_forecast'
    assert r['sky']=='Partly cloudy' and r['date']=='2026-12-01'
    assert r['valid_at']=='2026-12-01T12:00:00+04:00'
    p=payload();p['current']['is_day']=0
    assert normalise_conditions(p,NOW)['sky']=='Night'
    p['daily']['uv_index_max']=[None]
    assert normalise_conditions(p,NOW)['uv_index_max'] is None

@pytest.mark.parametrize('change',[
    lambda p:p.update(timezone='UTC'),
    lambda p:p['daily'].update(time=['2026-11-30']),
    lambda p:p['current'].update(time='2026-12-01T09:00'),
    lambda p:p['current'].update(cloud_cover=101),
    lambda p:p['daily'].update(uv_index_max=[-1]),
])
def test_wrong_day_stale_or_invalid_data_are_rejected(change):
    p=payload();change(p)
    with pytest.raises((ValueError,IndexError)):normalise_conditions(p,NOW)

def test_success_cached_for_fifteen_minutes_and_nonblocking_during_refresh():
    calls=[];mono=[0]
    service=ConditionsService(fetcher=lambda:(calls.append(1) or payload()),now=lambda:NOW,monotonic=lambda:mono[0])
    assert service.get()['status']=='available'
    mono[0]=899;assert service.get()['status']=='available' and len(calls)==1
    mono[0]=901
    with service.lock:assert service.get()['reason']=='refresh_in_progress'
    assert service.get()['status']=='available' and len(calls)==2

def test_failure_does_not_invent_values_or_hammer_provider():
    calls=[];mono=[0]
    def fail():calls.append(1);raise requests.Timeout('synthetic test only')
    service=ConditionsService(fetcher=fail,now=lambda:NOW,monotonic=lambda:mono[0])
    result=service.get();assert result['status']=='unavailable' and 'uv_index_max' not in result
    service.get();assert len(calls)==1
    mono[0]=61;service.get();assert len(calls)==2

def test_midnight_invalidates_previous_days_cached_uv():
    now=[NOW];current=[payload()]
    service=ConditionsService(fetcher=lambda:copy.deepcopy(current[0]),now=lambda:now[0],monotonic=lambda:0)
    assert service.get()['date']=='2026-12-01'
    now[0]=dt.datetime(2026,12,2,0,1,tzinfo=DUBAI)
    result=service.get();assert result['status']=='unavailable' and result['date']=='2026-12-02'
