import test from 'node:test';
import assert from 'node:assert/strict';
import {LatestQueue, api} from '../src/api.js';
import {arrivalText, assumedSunTime, buildingName, dubaiFields, dubaiISO, instantInDubai, isHeightUnknown, journeyQuery, routeView, sameDayDeadline, sunRange, withinBoundary} from '../src/model.js';
import {districtPlaces, searchPlaces, mapSelection, mapEndpoint} from '../src/places.js';
import {detourMessage, hasNearbyScreeningPath, longestSunnyStretch, sameShortestPath, sunlightPercentages, sunlightShareLabel, assessWalkingTradeoff} from '../src/walk.js';
import proj4 from 'proj4';
import {sunlightTimeNotice} from '../src/model.js';

test('time notice distinguishes night, low sun and unsupported walking samples',()=>{
  assert.equal(sunlightTimeNotice({time:'12:00'}),null);
  const night=sunlightTimeNotice({night:true,time:'22:00'});
  assert.equal(night.kind,'night');assert.match(night.message,/shortest walk/);
  const low=sunlightTimeNotice({unsupported:true,time:'17:00'});
  assert.equal(low.kind,'low-sun');assert.match(low.message,/shadow model/);
  assert.match(sunlightTimeNotice({unsupported:true,duringWalk:true}).message,/departure time/);
});

const tick = () => new Promise(resolve => setTimeout(resolve, 0));
test('same-route message uses geometry, not identical rounded walking or sunlight values', () => {
  const a={partial_modelled_unshaded_time_s:300,walking_time_s:600,unmodelled_path_time_s:0,height_unknown_time_s:0,
    geometry:{type:'LineString',coordinates:[[55.26,25.19],[55.27,25.20]]}};
  assert.equal(assessWalkingTradeoff(a,{...a,geometry:structuredClone(a.geometry)}).decision,'same_route');
  const different={...a,geometry:{type:'LineString',coordinates:[[55.26,25.19],[55.28,25.20]]}};
  assert.equal(assessWalkingTradeoff(a,different).decision,'no_difference');
  assert.equal(assessWalkingTradeoff(a,a,{status:'no_feasible_arrival'}).decision,'unavailable');
});
test('practical tradeoff requires meaningful absolute/relative savings and pays for the detour', () => {
  const route=(sun,walk,unknown=0)=>({partial_modelled_unshaded_time_s:sun,walking_time_s:walk,unmodelled_path_time_s:0,height_unknown_time_s:unknown});
  assert.equal(assessWalkingTradeoff(route(500,810,460),route(246,837,200)).decision,'worthwhile');
  assert.equal(assessWalkingTradeoff(route(500,810,460),route(246,837,200)).confidence,'low');
  assert.equal(assessWalkingTradeoff(route(174,738),route(132,978)).decision,'keep_shortest');
  assert.equal(assessWalkingTradeoff(route(1000,1200),route(900,1230)).decision,'keep_shortest');
  assert.equal(assessWalkingTradeoff(route(300,600),route(200,750)).decision,'keep_shortest');
  assert.equal(assessWalkingTradeoff(route(400,600),route(340,660)).decision,'worthwhile');
});
test('practical tradeoff preserves coverage, night, detour and arrival constraints', () => {
  const a={partial_modelled_unshaded_time_s:300,walking_time_s:600,unmodelled_path_time_s:0,height_unknown_time_s:0};
  const b={...a,partial_modelled_unshaded_time_s:100,walking_time_s:630,arrival:'2026-11-30T12:11:00+04:00'};
  assert.equal(assessWalkingTradeoff({...a,unmodelled_path_time_s:10},b).decision,'insufficient_data');
  assert.equal(assessWalkingTradeoff({...a,partial_modelled_unshaded_time_s:0},b).decision,'keep_shortest');
  assert.equal(assessWalkingTradeoff(a,b,{max_detour_seconds:20}).decision,'unavailable');
  assert.equal(assessWalkingTradeoff(a,b,{arrival_deadline:'2026-11-30T12:10:00+04:00'}).decision,'unavailable');
  assert.equal(assessWalkingTradeoff(a,b,{status:'no_feasible_departure'}).decision,'unavailable');
});
test('sun reduction compares exposure minutes rather than the percentage of each walk', () => {
  const route = (sun, walk) => ({partial_modelled_unshaded_time_s:sun,walking_time_s:walk,unmodelled_path_time_s:0});
  const r = sunlightPercentages(route(360,480),route(180,600));
  assert.equal(r.baselineShare,75); assert.equal(r.alternativeShare,30);
  assert.equal(r.reduction,50); // Not a 60% reduction in route exposure fractions.
  assert.equal(sunlightPercentages(route(60,480),route(120,600)).reduction,-100);
});
test('percentages never hide structural unknowns or divide by zero at night', () => {
  const route = {partial_modelled_unshaded_time_s:0,walking_time_s:300,unmodelled_path_time_s:0};
  assert.equal(sunlightPercentages(route,route).reason,'zero_baseline');
  assert.equal(sunlightPercentages(route,route).reduction,null);
  const partial = {...route,partial_modelled_unshaded_time_s:60,unmodelled_path_time_s:40};
  assert.equal(sunlightPercentages(partial,route).baselineShare,null);
  assert.equal(sunlightPercentages(partial,route).reduction,null);
  assert.equal(sunlightPercentages(null,route).reduction,null);
});
test('partial percentage ranges include unknown exposure and round outwards',()=>{
  const route={walking_time_s:2706,unmodelled_path_time_s:240,partial_modelled_unshaded_time_s:1200,sun_time_bounds_s:{lower:966,upper:1602}};
  assert.equal(sunlightShareLabel(route,null),'35–60% sun');
  assert.equal(sunlightPercentages(route,route).reduction,null);
  assert.equal(sunlightShareLabel(route,44.35),'≈44% sun');
  assert.equal(sunlightShareLabel({...route,sun_time_bounds_s:{lower:0,upper:2706}},null),'0–100% sun');
});
test('invalid or missing sunlight bounds never fabricate a percentage',()=>{
  assert.equal(sunlightShareLabel(null,null),'Exposure unavailable');
  for(const bounds of [{lower:100,upper:50},{lower:-1,upper:30},{lower:0,upper:601},{lower:0,upper:NaN}])
    assert.equal(sunlightShareLabel({walking_time_s:600,sun_time_bounds_s:bounds},null),'Exposure unavailable');
});
test('access suggestions survive API errors for explicit endpoint selection', async () => {
  const details = [{endpoint:'origin', suggested_access_point:{coordinate:[55.26,25.19]}}];
  await assert.rejects(api('/api/routes/compare', {}, {fetcher:async () => ({ok:false,status:422,json:async () => ({error:{code:'no_nearby_path',message:'Choose access',details}})})}), error => error.code === 'no_nearby_path' && error.details === details);
});
test('latest queue drops a stale active response and runs only the latest pending shadow', async () => {
  const q = new LatestQueue(), results = [];
  let finish;
  q.submit('shadow', () => new Promise(r => {finish = r;}), x => results.push(x), assert.fail);
  q.submit('shadow', async () => 'discarded queued', x => results.push(x), assert.fail);
  q.submit('shadow', async () => 'new shadow', x => results.push(x), assert.fail);
  q.submit('journey', async () => 'journey first', x => results.push(x), assert.fail);
  finish('stale active'); await tick();
  assert.deepEqual(results, ['journey first', 'new shadow']);
});
test('invalidated route success and error cannot overwrite a newer selection', async () => {
  const q = new LatestQueue(); let reject;
  q.submit('journey', () => new Promise((_, r) => {reject = r;}), assert.fail, assert.fail);
  q.invalidate('journey'); reject(new Error('old error')); await tick();
  assert.equal(q.running, false);
});
test('busy retries are bounded and do not retry unsupported requests', async () => {
  let calls = 0, waits = 0;
  await assert.rejects(api('/test', null, {fetcher: async () => {calls++; return {ok: false, status: 503, headers: new Headers(), json: async () => ({error: {code: 'engine_busy', message: 'busy'}})};}, pause: async () => {waits++;}}), {code: 'engine_busy'});
  assert.equal(calls, 7); assert.equal(waits, 6);
  calls = 0;
  await assert.rejects(api('/test', null, {fetcher: async () => {calls++; return {ok: false, status: 422, json: async () => ({error: {code: 'unsupported_low_sun', message: 'Low sun'}})};}}), {code: 'unsupported_low_sun'});
  assert.equal(calls, 1);
});
test('uncertain recommendation stays null while alternative remains inspectable', () => {
  const alternative = {walking_time_s: 600, modelled_sun_time_s: null, sun_time_bounds_s: {lower: 0, upper: 300}};
  const raw = {status: 'trade_off_uncertain', recommendation: null, candidate_for_review: alternative};
  assert.equal(routeView(raw).uncertain, true);
  assert.equal(routeView(raw).alternative, alternative);
  assert.equal(raw.recommendation, null);
  assert.equal(sunRange(alternative), '0.0–5.0 min');
  assert.equal(sunRange({modelled_sun_time_s: null}), 'Unknown');
});
test('departure plan and its same-time baseline remain separate from earliest baseline', () => {
  const same = {walking_time_s: 500}, earliest = {walking_time_s: 490};
  const v = routeView({status: 'departure_trade_off_uncertain', recommendation: null, earliest_shortest_baseline: earliest,
    candidate_for_review: {route: {walking_time_s: 550}, same_departure_baseline: same}}, true);
  assert.equal(v.baseline, same); assert.equal(v.uncertain, true);
});
test('Dubai timestamp does not depend on browser timezone; holes reject map picks', () => {
  assert.equal(dubaiISO('2026-11-30', '12:00'), '2026-11-30T12:00:00+04:00');
  assert.throws(() => dubaiISO('', '12:00'));
  const polygon = {type: 'Polygon', coordinates: [[[0,0],[10,0],[10,10],[0,10],[0,0]], [[4,4],[6,4],[6,6],[4,6],[4,4]]]};
  assert.equal(withinBoundary([1, 1], polygon), true);
  assert.equal(withinBoundary([5, 5], polygon), false);
  assert.equal(withinBoundary([20, 1], polygon), false);
});

test('Dubai defaults and arrival display handle the date changing at midnight', () => {
  assert.deepEqual(dubaiFields('2026-11-29T20:04:00Z'), {date: '2026-11-30', time: '00:04'});
  assert.equal(arrivalText('2026-11-29T20:04:00Z', '2026-11-29'), '00:04 (2026-11-30)');
  assert.equal(arrivalText('2026-11-30T12:13:24+04:00', '2026-11-30'), '12:13');
  assert.equal(instantInDubai('2026-11-29T20:04:45.123Z'), '2026-11-30T00:04:45.123+04:00');
});

test('arrival deadlines stay on the selected day and must follow the earliest departure', () => {
  const departure = dubaiISO('2026-11-30', '22:00');
  assert.equal(sameDayDeadline('2026-11-30', departure, '23:00'), '2026-11-30T23:00:00+04:00');
  assert.throws(() => sameDayDeadline('2026-11-30', departure, '22:00'), /after the earliest departure/);
  assert.throws(() => sameDayDeadline('2026-11-30', departure, '00:30'), /on the selected date/);
});

test('journey requests use the existing fixed-time or departure-search contract', () => {
  const origin = [55, 25], destination = [55.1, 25];
  const inputs = {origin, destination, date: '2026-11-30', time: '12:00', deadline: '', wait: 10, network: 'screening', detour: 2};
  const common = {origin, destination, mode: 'screening', max_detour_seconds: 120};
  const departure = '2026-11-30T12:00:00+04:00';
  assert.deepEqual(journeyQuery(inputs), {
    path: '/api/routes/compare', body: {...common, departure}, optimisation: false,
  });
  assert.deepEqual(journeyQuery({...inputs, deadline: '12:30'}), {
    path: '/api/departures/optimise',
    body: {...common, earliest_departure: departure, arrival_deadline: '2026-11-30T12:30:00+04:00', max_wait_seconds: 600},
    optimisation: true,
  });
  assert.equal(journeyQuery({...inputs, instant: new Date('2026-11-30T08:00:31Z')}).body.departure, '2026-11-30T12:00:31.000+04:00');
});

test('assumed sunlight includes unresolved-height segments but excludes unmodelled paths', () => {
  const route = Object.freeze({
    partial_modelled_unshaded_time_s: 180, height_unknown_time_s: 120, unmodelled_path_time_s: 180,
    modelled_sun_time_s: null, sun_time_bounds_s: {lower: 60, upper: 360},
  });
  assert.equal(assumedSunTime(route), 180);
  assert.equal(sunRange(route), '1.0–6.0 min');
  assert.equal(route.modelled_sun_time_s, null);
  assert.equal(assumedSunTime({partial_modelled_unshaded_time_s: 0}), 0);
  assert.equal(assumedSunTime({modelled_sun_time_s: null}), null);
  assert.equal(isHeightUnknown({category: 'unknown', unknown_reason: 'unresolved_building_influence'}), true);
  assert.equal(isHeightUnknown({category: 'unknown', unknown_reason: 'unmodelled_structure'}), false);
});

test('district search uses the alternate names and exposes locations for duplicate labels', () => {
  const footprint = {type: 'Polygon', coordinates: [[[0,0],[10,0],[10,10],[0,10],[0,0]], [[4,4],[6,4],[6,6],[4,6],[4,4]]]};
  const buildings = {features: [{properties: {building_id: 'a', name_en: 'Tower', name: 'البرج'}, geometry: footprint}]};
  const places = {features: [{properties: {osm_id: 7, name: 'Tower', kind: 'cafe'}, geometry: {type: 'Point', coordinates: [15,15]}}]};
  const entries = districtPlaces(buildings, places);
  assert.deepEqual(searchPlaces(entries, 'tOw').map(p => p.id), ['building:a', 'place:7']);
  assert.equal(searchPlaces(entries, 'البر')[0].id, 'building:a');
  assert.ok(withinBoundary(entries[0].coordinate, footprint));
  assert.notEqual(entries[0].detail, entries[1].detail);
});

test('stretch geometry follows the route in the engine CRS and stops at shade, night and unmodelled sections', () => {
  const toGeo = proj4('EPSG:32640', 'EPSG:4326');
  const coordinates = [[320000, 2787000], [320060, 2787000], [320060, 2787040]].map(point => toGeo.forward(point));
  const segment = (category, length_m, unknown_reason = null) => ({category, length_m, duration_s: length_m / 1.3, unknown_reason});
  const route = {geometry: {type: 'LineString', coordinates}, fingerprint: [
    segment('sun', 6), segment('night', 2), segment('sun', 5), segment('unknown', 7, 'unmodelled_structure'),
    segment('shade', 20), segment('sun', 18), segment('unknown', 19, 'unresolved_building_influence'), segment('shade', 23),
  ]};
  const stretch = longestSunnyStretch(route, 'EPSG:32640');
  assert.equal(stretch.start_m, 40);
  assert.equal(stretch.end_m, 77);
  assert.equal(stretch.assumed_s, 19 / 1.3);
  const [[x0, y0], [x1, y1], [x2, y2]] = stretch.geometry.coordinates.map(point => toGeo.inverse(point));
  assert.ok(Math.hypot(x0-320040, y0-2787000) < .01);
  assert.ok(Math.hypot(x1-320060, y1-2787000) < .01);
  assert.ok(Math.hypot(x2-320060, y2-2787017) < .01);
  assert.equal(longestSunnyStretch({fingerprint: [segment('night', 100)]}, 'EPSG:32640'), null);
});

test('later comparison rejects any changed geometry and detour copy keeps incomplete exposure conditional', () => {
  const route = {strategy: 'shortest', walking_time_s: 300, partial_modelled_unshaded_time_s: 200, height_unknown_time_s: 70,
    geometry: {type: 'LineString', coordinates: [[55, 25], [55.1, 25]]}};
  assert.equal(sameShortestPath(route, structuredClone(route)), true);
  assert.equal(sameShortestPath(route, {...route, geometry: {...route.geometry, coordinates: [[55, 25], [55.1, 25.01]]}}), false);
  assert.match(detourMessage(route, {...route, walking_time_s: 360, partial_modelled_unshaded_time_s: 170, height_unknown_time_s: 50, unmodelled_path_time_s: 20}),
    /adds 1.0 min of walking and shows 0.5 min less estimated sun on the modelled sections only under the assumed-sun rule/);
});

test('screening access checks the walking network against the snap radius', () => {
  const toGeo = proj4('EPSG:32640', 'EPSG:4326');
  const roads = {features: [{geometry: {type: 'LineString', coordinates: [[320000, 2787000], [320060, 2787000]].map(point => toGeo.forward(point))}}]};
  assert.equal(hasNearbyScreeningPath(toGeo.forward([320030, 2787035]), roads, 'EPSG:32640', 35), true);
  assert.equal(hasNearbyScreeningPath(toGeo.forward([320030, 2787036]), roads, 'EPSG:32640', 35), false);
});

test('building names use the supplied English or local label, or show that it is unavailable', () => {
  assert.equal(buildingName({name_en: 'English name', name: 'Local name'}), 'English name');
  assert.equal(buildingName({name_en: ' ', name: 'Local name'}), 'Local name');
  assert.equal(buildingName({name_en: null, name: null}), 'Building name unavailable');
});

test('map selections preserve real names and update the active endpoint without mutating search entries', () => {
  const place = {id:'building:a', name:'Falcon Tower', coordinate:[55.1,25.1], inCoverage:false};
  const boundary = {type:'Polygon', coordinates:[[[55,25],[56,25],[56,26],[55,26],[55,25]]]};
  const result = mapSelection([55.2,25.2], place, 'destination', boundary);
  assert.equal(result.name,'Falcon Tower');
  assert.equal(result.id,place.id);
  assert.deepEqual(result.coordinate,[55.2,25.2]);
  assert.equal(result.inCoverage,true);
  assert.equal(place.inCoverage,false);
  assert.equal(mapEndpoint('origin','destination'),'origin');
  assert.equal(mapEndpoint(null,'destination'),'destination');
  assert.equal(mapEndpoint(null,null),'origin');
  assert.equal(mapSelection([55.3,25.3],null,'origin',boundary).name,'Selected start');
  assert.equal(mapSelection([57,25.3],place,'origin',boundary).inCoverage,false);
});
