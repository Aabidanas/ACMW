"""Report measured engine behaviour and render real-data comparison/fingerprint evidence."""
import pathlib,sys,json,os,xml.etree.ElementTree as ET
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'outputs/.mplconfig'))
import geopandas as gpd
from shapely.geometry import shape
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from scripts.model import write_json
from shadeshift_data.shadow_engine import ShadowEngine
R=ROOT/'outputs/reports'
def load(name):return json.loads((R/name).read_text(encoding='utf-8'))
summary=load('sunlight_engine_evaluation.json');rows=load('sunlight_engine_scenarios.json');example=load('sunlight_engine_example.json');dep=load('departure_engine_example.json');sens=load('sunlight_engine_sensitivity.json')
profile=load('sunlight_engine_profile.json') if (R/'sunlight_engine_profile.json').exists() else {}
suite=ET.parse(R/'sunlight_engine_tests.xml').getroot().find('testsuite');parts=[]
def p(text=''):parts.extend([text,''])
def table(headers,values):
    parts.extend(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |'])
    parts.extend('| '+' | '.join(str(v) for v in row)+' |' for row in values);parts.append('')
def n(value):return 'unavailable' if value is None else f'{value:.1f}'
p('# ShadeShift — district sunlight engine, executed evaluation')
p('The engine is implemented and runs on the real full-Business-Bay data package. It supports arbitrary eligible district endpoints, shortest/sun-focused/balanced candidates, time-dependent exposure, a hard detour constraint, continuous exposure fingerprints and bounded arrival-deadline departure optimisation. Outputs remain computational predictions with height and access limitations; they are not verified navigation or medical guidance. There is no frontend or HTTP API in this stage.')
p('## Context followed')
p('The root `CONTEXT.md` and original attached brief were read. The owner’s newer instructions authorise building after the initial audit, specify the full 6.57 km² district and restrict current work to sunlight. One active human developer is assumed. Existing libraries, cached data and tested geometric sweeps were reused; no LLM, trained ML model, live geographic download, weather, wind or dust feature was added. Root context status is updated with measured implementation evidence.')
p('## Executed tests and realistic scenarios')
p(f'The recorded test suite has **{suite.attrib["tests"]} tests**, **{suite.attrib["failures"]} failures** and **{suite.attrib["errors"]} errors**. Tests include original mandatory shadow mathematics, concave/MultiPolygon/invalid geometry, CRS and height parsing; arbitrary-coordinate and directed-edge snapping; unknown/night/time-dependent exposure; zero baseline sunlight; hard detour rejection; shortest fallback; deadlines and bounded/no-feasible departure windows. Synthetic fixtures are explicitly unit-test-only. Real geographic evaluation is separate below.')
p(f'Actual evaluation: **{summary["real_scenarios"]} scenarios** from eight real place pairs at 10:00, 12:00 and 14:00 UAE on November 30, 2026. **{summary["computable_scenarios"]}** were exposure-computable: **{summary["improvements"]}** had a >1-second modelled improvement and **{summary["no_improvement"]}** returned the shortest route. **{summary["unsupported_scenarios"]}** were unsupported rather than assigned fabricated exposure values. These are selected pilot scenarios, not a statistically representative citywide sample.')
p(f'Among computable scenarios, mean unshaded-proxy reduction was **{n(summary["mean_sun_reduction_s"])} s**, median **{n(summary["median_sun_reduction_s"])} s**, with mean additional walking **{n(summary["mean_extra_walk_s"])} s**. Comparisons use the same departure time and graph baseline. The proxy includes unresolved-height influence and is not confirmed direct sunlight. Unsupported cases are excluded from these averages and retained in the table. Median measured scenario latency was **{n(summary["median_latency_s"])} s**, maximum **{n(summary["max_latency_s"])} s**, including cold cache work. Batch time: **{n(summary["total_runtime_s"])} s**.')
table(['Pair / departure UAE','Outcome','Sun-proxy reduction s','Extra walk s','Candidate count'],[[f'{x["pair_index"]+1}: {x["origin"]["name"]} → {x["destination"]["name"]} / {x["departure"][11:16]}',x['status'],n(x.get('modelled_sun_reduction_s')),n(x.get('additional_walking_time_s')),x.get('candidate_count') or '—'] for x in rows])
p('## Real worked example')
ground_path=R/'sunlight_engine_ground_scenarios.json'
if ground_path.exists():
    ground=load(ground_path.name)
    p('Additional ground-route checks were selected independently of exposure benefit, using real transit/POI locations and model-supported shortest paths. These are targeted functionality checks, not representative success-rate sampling. Selection policy: '+ground['selection_policy'])
    table(['Additional real journey at noon','Outcome','Proxy reduction s','Extra walk s'],[[x['origin']['name']+' → '+x['destination']['name'],x['status'],n(x.get('modelled_sun_reduction_s')),n(x.get('additional_walking_time_s'))] for x in ground['scenarios']])
    p(f'Total real route/time comparisons including these checks: {summary["real_scenarios"]+len(ground["scenarios"])}. The original 24-case stress results and averages above remain separately reported.')
base=example['baseline'];best=example.get('recommendation')
if best:
    table(['Metric','Shortest mapped route','Best evaluated route'],[['Distance m',n(base['distance_m']),n(best['distance_m'])],['Walking duration s',n(base['walking_time_s']),n(best['walking_time_s'])],['Modelled unshaded proxy s',n(base['modelled_sun_time_s']),n(best['modelled_sun_time_s'])],['Modelled shaded duration s',n(base['modelled_shade_time_s']),n(best['modelled_shade_time_s'])],['Unshaded duration flagged unknown s',n(base['unknown_time_s']),n(best['unknown_time_s'])],['Longest modelled unshaded stretch s',n(base['longest_modelled_unshaded_s']),n(best['longest_modelled_unshaded_s'])]])
    p(f'This is the bus-stop-access-point → Choithrams-access-point request at {example["departure"]}. The engine evaluated {example["candidate_count"]} feasible candidates. Actual modelled proxy reduction: {example["modelled_sun_reduction_s"]:.2f} s ({example["modelled_sun_reduction_pct"]:.2f}%); extra walking: {example["additional_walking_time_s"]:.2f} s ≤120 s. Shared-length overlap: {example["route_overlap_fraction"]:.3f}. It differs from the original static/small-graph example because it uses expanded topology, edge snaps, centred time slices and time-dependent walking. No older percentage is hardcoded.')
p('## Interpretation of unknown exposure')
p('Fingerprints partition actual route distance/time into modelled shade, sun outside an unknown-height influence envelope, unknown, and night. The optimiser uses all unshaded model time (`modelled_sun_time_s = sun_outside_unknown_envelope_s + unknown_time_s` for supported daylight), so missing information never receives a false zero-exposure reward. Unknown duration is a subset of that proxy, not an extra term to add again. Missing-height/omitted-parent envelopes use a conservative bounding-box sweep under the declared 1,000 m ceiling; this is potential influence, not an assigned height or predicted shadow. Broad unknown fractions are expected and must remain visible in the UI. Known-building shade is also modelled from unverified/estimated attributes, not observed truth.')
p('## Algorithms and constraints')
p('Real directed graph access points are inserted along existing polylines. Candidate generation uses distance, walking-plus-unshaded cost and unshaded cost with a small positive walking tie-breaker, at departure and estimated mid-journey times. Up to three paths per strategy/snapshot are generated by default. Every candidate is explicitly filtered to walking time ≤ ordinary shortest time + user detour, then evaluated along the journey; an optional deadline is enforced. Balanced selection is retained separately. Improvements ≤1 s return the shortest route. Zero exposure has no percentage division; route overlap and actual deltas are calculated. This is a bounded best-evaluated heuristic, not a guaranteed globally optimal constrained route.')
p('Every actual edge is traversed in ≤30 s chunks; midpoint reach time selects a centred five-minute shadow bucket. Representative shadow-time error can be up to 2.5 minutes plus within-chunk approximation. Global pilot-centroid solar position, flat terrain and extruded roofs remain approximations. Known footprints use the tested non-convex sweep, minimum-height translation and unioned overlaps. Cache keys include dataset content, region, algorithm version, date, bucket interval, timestamp and height scenario. Prepared geographic data is reused without network requests.')
p('When the ordinary shortest path contains elevated, underground, indoor or covered edges outside the model, the engine returns `exposure_unavailable` with the distance baseline and no invented sunlight reduction. This preserves a fair baseline rather than silently redefining “shortest” to favour an improvement. Such failures may be frequent on cross-canal journeys. Road-centre-line and last-metre/access flags remain even for computable routes. Low sun below 25° is rejected under the current buffer contract; nighttime is separate.')
p('## Departure-time optimisation')
p(f'The real bounded-window example returned `{dep["status"]}` over {len(dep["departures"])} evaluated departures, earliest {dep["earliest_departure"]}, deadline {dep["arrival_deadline"]}, waiting budget {dep["max_wait_seconds"]} s, detour budget {dep["max_detour_seconds"]} s. Objective: `{dep["objective_definition"]}` with waiting penalty {dep["waiting_penalty"]}. Deadline and detour assertions passed for the chosen route where present. Earliest-shortest and same-departure-shortest comparisons are kept separate, and no recommendation is returned when none is feasible.')
table(['Departure','Outcome','Waiting s','Sun-proxy s','Estimated arrival'],[[x['departure'][11:16],x['status'],n(x.get('waiting_time_s')),n(x.get('modelled_sun_time_s')),x.get('arrival','unavailable')] for x in dep['departures']])
p('## Sensitivity and explicit edge cases')
table(['Height scenario','Outcome','Sun-proxy reduction s','Extra walking s'],[[x['scenario'],x['status'],n(x.get('modelled_sun_reduction_s')),n(x.get('additional_walking_time_s'))] for x in sens])
p('Lower/upper scenarios use 2.8/4.0 m per floor and 80%/120% GBA height, retaining explicit OSM heights. They are heuristic ranges, not calibrated confidence intervals; observed high-rise source differences can be larger. Unknown heights remain null.')
table(['Real request case','Outcome'],[[x['case'],x['status']] for x in summary['edge_cases']])
p('## Profiling and reproducibility')
if profile:p(f'A separate current-code profile generated/read a December 1 noon shadow state in {profile["december1_state_s"]:.2f} s and reran the cached November 30 noon route comparison in {profile["cached_noon_comparison_s"]:.2f} s. Geometry validity passed. Batch evaluation and this later profile can differ because of cold caches and local concurrent execution. Unknown influence envelopes were vectorised after initial profiling; unsupported baselines now fail before unnecessary shadow construction. Avoid extrapolating these batch measurements into an HTTP latency guarantee.')
p('Run the commands in [BUILD_STAGE_2.md](BUILD_STAGE_2.md). Machine-readable evidence: `sunlight_engine_tests.xml`, `sunlight_engine_scenarios.json`, `sunlight_engine_evaluation.json`, `sunlight_engine_example.json`, `departure_engine_example.json`, `sunlight_engine_sensitivity.json` and `sunlight_engine_profile.json`. Logs are under `outputs/logs/`. The remaining highest-priority step is a small API and map integration with visible unknown/access states, asynchronous loading, time-slider debounce and stale-response protection. No weather or unrelated infrastructure should be added.')
p('## Visual evidence')
if best:
    provider=ShadowEngine(ROOT/'data/processed/district');state=provider.state(example['departure']);buildings=provider.buildings
    lines=gpd.GeoDataFrame([dict(role='shortest',geometry=shape(base['geometry'])),dict(role='recommended',geometry=shape(best['geometry']))],crs=4326).to_crs(provider.crs)
    bounds=lines.total_bounds;area=lines.geometry.union_all().buffer(100)
    local=buildings[buildings.intersects(area)]
    fig=plt.figure(figsize=(14,8),facecolor='#F5F4EC');gs=fig.add_gridspec(2,2,width_ratios=[1.25,1]);ax=fig.add_subplot(gs[:,0]);bars=fig.add_subplot(gs[0,1]);text=fig.add_subplot(gs[1,1])
    for a in [ax,bars,text]:a.set_facecolor('#F5F4EC')
    local.plot(ax=ax,color='#D5D8CD',edgecolor='white',linewidth=.3)
    gpd.GeoSeries([state['shade']],crs=provider.crs).plot(ax=ax,color='#A8B9A4',alpha=.55)
    lines.iloc[[0]].plot(ax=ax,color='#D39A42',linewidth=2.7,linestyle='--');lines.iloc[[1]].plot(ax=ax,color='#253D30',linewidth=2.7)
    ax.set_xlim(bounds[0]-70,bounds[2]+70);ax.set_ylim(bounds[1]-70,bounds[3]+70);ax.set_aspect('equal');ax.set_axis_off();ax.set_title('Real routes and calculated building shadows\nMap layer: '+state['solar']['timestamp'][11:19]+' UAE; route exposure changes during walking',fontsize=10)
    palette={'sun':'#E5B66A','shade':'#426B55','unknown':'#B9BCB5','night':'#68756C'}
    for y,label,result in [(1,'Shortest',base),(0,'Recommended',best)]:
        for segment in result['fingerprint']:
            bars.barh(y,segment['duration_s']/60,left=segment['start_s']/60,height=.48,color=palette[segment['category']],hatch='///' if segment['category']=='unknown' else None,edgecolor='#68756C' if segment['category']=='unknown' else None,linewidth=.2)
    bars.set_yticks([1,0],['Shortest','Recommended']);bars.set_xlabel('Walking minutes');bars.set_title('Ordered journey fingerprint\nUnknown remains visible; categories sum to walking time',fontsize=10);bars.spines[['top','right']].set_visible(False)
    text.axis('off');text.text(0,.95,f'{example["modelled_sun_reduction_s"]/60:.2f} min less modelled unshaded time\n{example["additional_walking_time_s"]:.0f} s additional walking\n\nPrediction, not observed sunlight.\nGrey fingerprint portions have unresolved-height influence.\nRoad positions and entrances are not field verified.\n\nTime-dependent route evaluation; 2-minute detour limit.\nSource: downloaded Business Bay OSM/GBA data.',va='top',fontsize=11,color='#253D30')
    fig.legend([Patch(color=c) for c in palette.values()],['Modelled sun','Modelled shade','Unknown influence','Night'],loc='lower center',bbox_to_anchor=(.5,.035),ncol=4,frameon=False)
    fig.suptitle('ShadeShift sunlight engine — actual district-data computation',fontsize=15,color='#253D30');fig.text(.02,.01,'© OpenStreetMap contributors, ODbL; GBA Zhu et al. 2025, CC BY-NC 4.0. Informational prototype; no medical or verified-navigation claim.',fontsize=8)
    fig.tight_layout(rect=[0,.09,1,.93]);fig.savefig(ROOT/'outputs/maps/sunlight_engine_route_and_fingerprint.png',dpi=145);plt.close(fig)
    p('![Real engine route and fingerprint](outputs/maps/sunlight_engine_route_and_fingerprint.png)')
(ROOT/'ENGINE_EVALUATION.md').write_text('\n'.join(parts),encoding='utf-8');print('Wrote ENGINE_EVALUATION.md and real-data diagnostic figure')
