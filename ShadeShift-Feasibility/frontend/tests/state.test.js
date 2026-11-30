import test from 'node:test';
import assert from 'node:assert/strict';
import {LatestQueue, api} from '../src/api.js';
import {arrivalText, assumedSunTime, buildingName, dubaiFields, dubaiISO, instantInDubai, isHeightUnknown, journeyQuery, routeView, sameDayDeadline, sunRange, withinBoundary} from '../src/model.js';
import {districtPlaces, searchPlaces} from '../src/places.js';
import {detourMessage, hasNearbyScreeningPath, longestSunnyStretch, sameShortestPath} from '../src/walk.js';
import proj4 from 'proj4';

const tick = () => new Promise(resolve => setTimeout(resolve, 0));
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
