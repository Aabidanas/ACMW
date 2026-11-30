import pathlib,sys,json,time
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shadeshift_data.routing_engine import SunlightRouter
from scripts.model import write_json
e=SunlightRouter(ROOT/'data/processed/district');t=time.perf_counter()
state=e.shadows.state('2026-12-01T12:00:00+04:00');state_s=time.perf_counter()-t
r=e.compare([55.2614374,25.1910917],[55.2668184,25.1927499],'2026-11-30T12:00:00+04:00')
write_json(ROOT/'outputs/reports/sunlight_engine_profile.json',dict(december1_state_s=state_s,state_valid=state['shade'].is_valid and state['unknown'].is_valid,state_cache_stats=e.shadows.stats,cached_noon_comparison_s=r['runtime_s'],status=r['status'],saving_s=r.get('modelled_sun_reduction_s')))
print('Profile complete',state_s,r['runtime_s'],flush=True)
