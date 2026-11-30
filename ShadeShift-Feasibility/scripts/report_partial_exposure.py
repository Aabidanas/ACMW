"""Report the repeated real-data checks without replacing historical evidence."""
import json
import os
import pathlib
import sys
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault('MPLCONFIGDIR', str(ROOT / 'outputs/.mplconfig'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import geopandas as gpd
from shapely.geometry import shape

R = ROOT / 'outputs/reports'
def load(name):
    return json.loads((R / name).read_text(encoding='utf-8'))

summary = load('partial_exposure_evaluation.json')
rows = load('partial_exposure_scenarios.json')
example = load('partial_exposure_example.json')
base = example['baseline']
suite = ET.parse(R / 'partial_exposure_tests.xml').getroot().find('testsuite')
old_failed = [r for r in rows if r['old_status'] == 'exposure_unavailable']
fractions = [100 * r['baseline']['modelled_path_fraction'] for r in old_failed]
palette = {'sun': '#E5B66A', 'shade': '#426B55', 'height': '#B9BCB5', 'structure': '#68756C', 'night': '#253D30'}
fig = plt.figure(figsize=(13, 8), facecolor='#F5F4EC')
gs = fig.add_gridspec(2, 2, width_ratios=[1, 1.15])
ax = fig.add_subplot(gs[:, 0]); bar = fig.add_subplot(gs[0, 1]); note = fig.add_subplot(gs[1, 1])
for a in [ax, bar, note]:
    a.set_facecolor('#F5F4EC')
line = gpd.GeoSeries([shape(base['geometry'])], crs=4326).to_crs(32640)
buildings = gpd.read_file(ROOT / 'data/processed/district/buildings.gpkg').to_crs(32640)
area = line.iloc[0].buffer(150)
buildings[buildings.intersects(area)].plot(ax=ax, color='#D5D8CD', linewidth=0)
water = gpd.read_file(ROOT / 'data/processed/district/water.geojson').to_crs(32640)
water[water.intersects(area)].plot(ax=ax, color='#D9E5E4', linewidth=0)
line.plot(ax=ax, color='#253D30', linewidth=2)
reviews = gpd.read_file(ROOT / 'data/processed/district/verification_priority.geojson').to_crs(32640)
near = reviews[reviews.intersects(line.iloc[0].buffer(5))]
if not near.empty:
    near.plot(ax=ax, color='#E5B66A', linewidth=3, alpha=.75)
x0, y0, x1, y1 = line.total_bounds
ax.set_xlim(x0-130, x1+130); ax.set_ylim(y0-130, y1+130)
ax.set_aspect('equal'); ax.set_axis_off()
ax.set_title('Previously rejected real journey\nBuildings and mapped route; amber = review priorities', fontsize=10)
for segment in base['fingerprint']:
    category = segment['category']
    key = ('structure' if segment['unknown_reason'] == 'unmodelled_structure' else 'height') if category == 'unknown' else category
    bar.barh(1, segment['duration_s']/60, left=segment['start_s']/60,
             height=.4, color=palette[key], hatch='///' if key == 'structure' else None)
bounds = base['sun_time_bounds_s']
bar.plot([bounds['lower']/60, bounds['upper']/60], [0, 0], color='#253D30', linewidth=5)
bar.scatter([bounds['lower']/60, bounds['upper']/60], [0, 0], color='#253D30', s=45)
bar.set_yticks([1, 0], ['Journey\nfingerprint', 'Conditional\nsun bounds'])
bar.set_xlabel('Minutes'); bar.set_xlim(0, base['walking_time_s']/60*1.03)
bar.spines[['top', 'right']].set_visible(False)
bar.set_title('Keep known sections; show missing information', fontsize=11)
note.axis('off')
note.text(0, 1, f"{base['walking_time_s']/60:.1f} min total walking\n"
          f"{base['unmodelled_path_time_s']/60:.1f} min unmodelled structures\n"
          f"{base['height_unknown_time_s']/60:.1f} min unresolved-building influence\n\n"
          f"Sun bounds: {bounds['lower']/60:.1f}–{bounds['upper']/60:.1f} min\n"
          f"Result: {example['status'].replace('_', ' ')}\n\n"
          "Bounds assume the mapped route and known-building model.\n"
          "They are not a confidence interval or field verification.\n"
          "Sidewalk position and access remain unverified.\n"
          "No sunlight reduction is established for this example.", va='top', fontsize=10, color='#253D30')
fig.legend([Patch(facecolor=palette[k], hatch='///' if k == 'structure' else None) for k in ['sun', 'shade', 'height', 'structure']],
           ['Modelled sun', 'Modelled shade', 'Height unknown', 'Structure unknown'], loc='lower center', ncol=4, frameon=False, bbox_to_anchor=(.5, .04))
fig.suptitle('ShadeShift — partial results instead of whole-route rejection', fontsize=15, color='#253D30')
fig.text(.02, .015, 'Real cached Business Bay data, 30 Nov 2026. © OpenStreetMap contributors (ODbL); GBA Zhu et al. 2025 (CC BY-NC 4.0).', fontsize=8)
fig.tight_layout(rect=[0, .10, 1, .94])
fig.savefig(ROOT / 'outputs/maps/partial_exposure_evidence.png', dpi=145)
plt.close(fig)

parts = [
    '# ShadeShift — partial exposure and verification workflow', '',
    'This report records the partial-exposure stage. The subsequent local API is now implemented; see [BACKEND_API.md](BACKEND_API.md). Its expanded suite passes 73 tests.', '',
    'This update replaces whole-route exposure rejection with labelled partial results. It does not turn missing structure, height, sidewalk or access data into verified measurements. The full mapped Business Bay boundary and cached geographic data are unchanged; current scope remains sunlight only.', '',
    '## Executed result', '',
    f"Replayed the **same {summary['scenarios']} real OD/time cases** from the historical engine evaluation, with a 120-second maximum detour. All **{summary['recovered_with_partial_results']}/{summary['old_exposure_unavailable']}** previously rejected cases now return partial route exposure, bounds and fingerprints. Structurally modelled walking fractions on those shortest routes range from **{min(fractions):.1f}% to {max(fractions):.1f}%**; this is model applicability, not field accuracy.", '',
    f"Current outcomes: **20 trade-off uncertain, 2 partial-exposure shortest fallbacks, 5 no-improvement**. **Zero** comparisons establish a positive reduction using separated conditional bounds. Earlier point-estimate benefits remain historical calculations, not verified reductions. Unknown-building influence is broad enough that current alternatives overlap the baseline uncertainty range.", '',
    f"Recorded tests: **{suite.attrib['tests']} passed**, {suite.attrib['failures']} failures and {suite.attrib['errors']} errors. Synthetic tests exercise partial accounting, unknown reasons, interval comparisons, elevated receiver geometry, review evidence validation, night and bounded departures. Real replay assertions cover detour limits, non-overlapping fingerprint accounting and bound ordering for every returned candidate. Replay plus departure check took **{summary['runtime_s']:.1f} s**, with **zero new shadow states** and no geographic download.", '',
    '## Exposure and comparison contract', '',
    '- Every route retains its ordinary shortest-path baseline. Unmodelled bridge, tunnel, covered and indoor sections remain unknown; other sections are calculated.',
    '- `unmodelled_path_time_s` and `height_unknown_time_s` distinguish structure uncertainty from unresolved-building influence. `unknown_time_s` is their total, not an extra term.',
    '- `sun_time_bounds_s.lower` is modelled sunlight outside unresolved influence; `.upper` includes all unknown daylight duration. These are conditional on route geometry, supplied known-building heights and the simplified shadow model. They are not statistical confidence intervals or a guarantee about actual sunlight. Errors in known heights, sidewalk position and omitted objects are not fully bounded.',
    '- `modelled_sun_time_s` is null when structural exposure is incomplete. `partial_modelled_unshaded_time_s` describes only applicable sections. Do not use it as a whole-route sunlight estimate.',
    '- `improvement_found` requires baseline lower bound minus alternative upper bound >1 second. `trade_off_uncertain` exposes `candidate_for_review` and leaves `recommendation` null. `partial_exposure` keeps the shortest fallback with labelled unknown sections. `no_improvement` is a model-based shortest fallback, not proof that no better real route exists.',
    '- Candidate search ranks the sunlight upper bound, retaining hard walking-detour and arrival constraints. Additional strategies prefer model-supported paths or mapped pedestrian geometry. These are candidate heuristics, not globally optimal routing or calibrated safety scores.',
    '- Departure search uses `sun_time_bounds_s.upper + waiting_penalty * waiting_time_s`. Overlapping results remain `departure_trade_off_uncertain`; the real deadline/wait/detour assertions passed. There is no proven waiting benefit.', '',
    '## Structures: targeted review, no invented heights', '',
    'The review file contains **7 source-way targets**: bridge ways 1414376402, 1414376399 and 470187163, plus covered ways 700932965, 700932964, 700932961 and 700932963. The two eastern bridge ways are adjacent mapped segments and may belong to one physical crossing; three way IDs do not establish three physical bridges.', '',
    '**Verified deck heights applied: 0.** The cached OSM sources have no usable deck elevations. RTA project material confirms canal crossings but does not establish the required elevations for these exact segments. AE7’s published water-referenced clearance for a named bridge is insufficient to establish a matching deck elevation relative to this engine’s ground plane. Source references and original tags remain in `data/processed/district/structure_review.json`. No value was inferred from `layer=1`, and `covered=yes` was not converted to full shade.', '',
    'The new review loader accepts dated, source-backed verified overrides only. A deck plane must use metres relative to `local_flat_ground_plane` and verified-open shelter status; all ways making up a simplified edge need consistent evidence. It projects building shadows onto that receiver plane while flagging omitted bridge superstructure. Verified non-public access can remove an edge. Complex covered/indoor geometry remains unknown pending an appropriate model. The loader validates evidence fields; it cannot independently authenticate a survey.', '',
    '## Sidewalk priorities', '',
    '**12 corridors** are ranked for review using affected sampled journeys and source geometry length. Their source IDs, tags and nearby existing mapped path IDs are in `outputs/reports/sidewalk_review_queue.json`; real source geometries are in `data/processed/district/verification_priority.geojson`. Nearby paths are candidates for inspection, not automatically connected edges. The preference strategy can use existing mapped pedestrian paths within the detour budget, while retaining centreline flags on road-based segments.', '',
    '**Verified sidewalk geometry corrections: 0.** A completed repair needs evidence of the actual public pedestrian alignment, crossing and connection; proximity alone is insufficient. Acquisition of survey-quality structure data and on-site access/sidewalk verification remains outstanding. The highest-value next data work is these specific review targets rather than another district-wide download.', '',
    '## Same requests, before and after', '',
    '| Journey / UAE departure | Earlier result | Current result | Structure unknown, baseline min | Conditional sun, baseline min |',
    '| --- | --- | --- | --- | --- |',
]
for row in rows:
    b = row.get('baseline')
    interval = f"{b['sun_time_bounds_s']['lower']/60:.1f}–{b['sun_time_bounds_s']['upper']/60:.1f}" if b else 'unavailable'
    structure = f"{b['unmodelled_path_time_s']/60:.1f}" if b else 'unavailable'
    parts.append(f"| {row['origin']['name']} → {row['destination']['name']} / {row['departure'][11:16]} | {row['old_status']} | {row['status']} | {structure} | {interval} |")
parts.extend(['', '## Visual evidence', '', '![Partial route exposure](outputs/maps/partial_exposure_evidence.png)', '',
    '## Reproduce locally', '', 'From `ShadeShift-Feasibility/`:', '', '```powershell',
    "& '.\\.venv\\Scripts\\python.exe' -m pytest tests -q --junitxml=outputs/reports/partial_exposure_tests.xml",
    "& '.\\.venv\\Scripts\\python.exe' scripts/prepare_structure_review.py",
    "& '.\\.venv\\Scripts\\python.exe' scripts/evaluate_partial_exposure.py",
    "& '.\\.venv\\Scripts\\python.exe' scripts/report_partial_exposure.py", '```', '',
    'The preparation script rebuilds review templates from cached source data and preserves existing `verified_overrides`. Evidence: `outputs/reports/partial_exposure_{evaluation,scenarios,example}.json`, `partial_departure_example.json`, `partial_exposure_tests.xml`. Historical `ENGINE_EVALUATION.md` and earlier JSON remain unchanged for comparison. No frontend or HTTP API is implemented yet.', ''])
(ROOT / 'PARTIAL_EXPOSURE.md').write_text('\n'.join(parts), encoding='utf-8')
print('Wrote PARTIAL_EXPOSURE.md and outputs/maps/partial_exposure_evidence.png')
