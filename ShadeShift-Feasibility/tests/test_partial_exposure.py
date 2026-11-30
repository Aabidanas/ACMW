"""Synthetic mathematical/topology fixtures; never interpreted as surveyed Dubai data."""
import json
import pytest
from shapely.geometry import LineString,box
from shadeshift_data.exposure import evaluate_steps
from shadeshift_data.shadow_engine import receiver_shadow
from shadeshift_data.departure_optimizer import optimise_departure
from shadeshift_data.structure_review import apply_structure_reviews
from shadeshift_data.solar import SunlightError
from test_sunlight_engine import FakeShadows,step,engine,endpoints

def test_partial_route_retains_calculable_sections_and_bounds():
    steps=[step(LineString([(0,0),(50,0)])),step(LineString([(50,0),(70,0)]),False),step(LineString([(70,0),(100,0)]))]
    r=evaluate_steps(steps,'2026-11-30T12:00:00+04:00',FakeShadows(box(0,-1,25,1)),speed=1)
    assert r['modelled_shade_time_s']==25 and r['unknown_time_s']==20
    assert r['partial_modelled_unshaded_time_s']==55
    assert r['sun_time_bounds_s']==dict(lower=55,upper=75)
    assert r['modelled_sun_time_s'] is None and r['exposure_status']=='partial_exposure'
    assert sum(x['duration_s'] for x in r['fingerprint'])==100
    assert any(x['unknown_reason']=='unmodelled_structure' for x in r['fingerprint'])

def test_structure_unknown_and_height_unknown_do_not_double_count():
    steps=[step(LineString([(0,0),(40,0)])),step(LineString([(40,0),(60,0)]),False)]
    r=evaluate_steps(steps,'2026-11-30T12:00:00+04:00',FakeShadows(unknown=box(0,-1,60,1)),speed=1)
    assert r['unknown_time_s']==60 and r['height_unknown_time_s']==40 and r['unmodelled_path_time_s']==20
    assert r['sun_time_bounds_s']==dict(lower=0,upper=60)

def test_unmodelled_bridge_at_night_has_no_daylight_exposure():
    r=evaluate_steps([step(LineString([(0,0),(50,0)]),False)],'2026-11-30T20:00:00+04:00',FakeShadows(night=True),speed=1)
    assert r['night_time_s']==50 and r['unknown_time_s']==0
    assert r['sun_time_bounds_s']==dict(lower=0,upper=0)

def test_verified_receiver_plane_reduces_displacement_and_handles_taller_receiver():
    b=box(0,0,1,1)
    assert receiver_shadow(b,20,0,45,180,10).bounds[3]-1==pytest.approx(10)
    assert receiver_shadow(b,20,0,45,180,0).bounds[3]-1==pytest.approx(20)
    assert receiver_shadow(b,20,0,45,180,20).is_empty

def test_overlapping_intervals_do_not_claim_certain_improvement(engine):
    a,z=endpoints();engine.shadows.unknown=box(324900,2786900,325300,2787100)
    r=engine.compare(a,z,'2026-11-30T12:00:00+04:00',30)
    assert r['status']=='trade_off_uncertain' and r['recommendation'] is None
    assert r['candidate_for_review'] is not None and r['minimum_conditional_sun_reduction_s']==0
    assert r['sun_reduction_bounds_s']['lower']<=0

def test_partial_baseline_can_support_conditional_interval_separation(engine):
    a,z=endpoints()
    for u,v in [(0,1),(1,0)]:
        for d in engine.router.graph[u][v].values():d['exposure_supported']=False
    r=engine.compare(a,z,'2026-11-30T12:00:00+04:00',30)
    assert r['baseline']['unmodelled_path_time_s']>0
    assert r['status']=='improvement_found' and r['minimum_conditional_sun_reduction_s']>0
    assert r['modelled_sun_reduction_s'] is None
    assert r['additional_walking_time_s']<=30

def test_zero_detour_keeps_partial_baseline_available(engine):
    a,z=endpoints()
    for d in engine.router.graph[0][1].values():d['exposure_supported']=False
    r=engine.compare(a,z,'2026-11-30T12:00:00+04:00',0)
    assert r['status']=='partial_exposure' and r['recommendation'] is not None
    assert r['additional_walking_time_s']==0 and len(r['baseline']['fingerprint'])>0

def test_departure_uncertainty_stays_visible_and_respects_deadline(engine):
    a,z=endpoints();engine.shadows.unknown=box(324900,2786900,325300,2787100)
    r=optimise_departure(engine,a,z,'2026-11-30T12:00:00+04:00','2026-11-30T12:20:00+04:00',max_wait_seconds=600)
    assert r['status']=='departure_trade_off_uncertain' and r['recommendation'] is None
    assert r['candidate_for_review']['waiting_time_s']<=600

def write_review(engine,override):
    p=engine.router.data_dir/'structure_review.json';p.write_text(json.dumps(dict(targets=[dict(osm_way_id=1,review_flags=['bridge_deck_elevation_unknown'])],verified_overrides=override)))

def test_layer_number_does_not_become_height(engine):
    for d in engine.router.graph[0][1].values():d.update(bridge='yes',layer='1',exposure_supported=False)
    write_review(engine,[]);result=apply_structure_reviews(engine.router)
    assert result['verified_elevations_applied']==0
    assert all('receiver_elevation_m' not in d for d in engine.router.graph[0][1].values())

def test_unsourced_or_wrong_datum_override_rejected(engine):
    write_review(engine,[dict(osm_way_id=1,deck_elevation_m=8.5)])
    with pytest.raises(SunlightError):apply_structure_reviews(engine.router)
    write_review(engine,[dict(osm_way_id=1,deck_elevation_m=8.5,verification_status='verified',source_url='https://example.test/SYNTHETIC-FIXTURE',verified_at='2026-11-30',vertical_reference='water_clearance',shelter_status='verified_open')])
    with pytest.raises(SunlightError):apply_structure_reviews(engine.router)

def test_source_backed_fixture_override_sets_receiver_plane(engine):
    for d in engine.router.graph[0][1].values():d.update(bridge='yes',layer='1',exposure_supported=False)
    write_review(engine,[dict(osm_way_id=1,deck_elevation_m=10,verification_status='verified',source_url='https://example.test/SYNTHETIC-FIXTURE',verified_at='2026-11-30',vertical_reference='local_flat_ground_plane',shelter_status='verified_open')])
    result=apply_structure_reviews(engine.router)
    assert result['verified_elevations_applied']==1
    assert all(d['receiver_elevation_m']==10 and d['exposure_supported'] for d in engine.router.graph[0][1].values())
