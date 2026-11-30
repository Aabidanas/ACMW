import test from 'node:test';
import assert from 'node:assert/strict';
import {LatestQueue, api} from '../src/api.js';
import {routeView, sunRange, dubaiISO, withinBoundary} from '../src/model.js';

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
