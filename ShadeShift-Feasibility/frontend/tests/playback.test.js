import test from 'node:test';
import assert from 'node:assert/strict';
import proj4 from 'proj4';
import {buildPlayback,playbackFrame,playbackRoute} from '../src/playback.js';

// Synthetic metre-based fixture tests interpolation and counters, not real shade.
function fixture(){
  const geo=proj4('EPSG:32640','EPSG:4326');
  return {walking_time_s:120,geometry:{type:'LineString',coordinates:[[320000,2787000],[320040,2787000],[320040,2787080]].map(p=>geo.forward(p))},
    fingerprint:[
      {category:'sun',start_s:0,duration_s:30,length_m:30},
      {category:'shade',start_s:30,duration_s:30,length_m:30},
      {category:'unknown',unknown_reason:'unresolved_building_influence',start_s:60,duration_s:30,length_m:30},
      {category:'unknown',unknown_reason:'unverified_structure',start_s:90,duration_s:30,length_m:30},
    ]};
}
test('walk follows metric path through bends and clamps endpoints',()=>{
  const r=fixture(),m=buildPlayback(r,'EPSG:32640','2026-11-30T12:00:00+04:00');assert.ok(m);
  const f=playbackFrame(m,50),xy=proj4('EPSG:4326','EPSG:32640',f.coordinate);
  assert.ok(Math.abs(xy[0]-320040)<.001 && Math.abs(xy[1]-2787010)<.001);
  assert.deepEqual(playbackFrame(m,-1).coordinate,r.geometry.coordinates[0]);
  assert.deepEqual(playbackFrame(m,1000).coordinate,r.geometry.coordinates.at(-1));
  assert.equal(playbackFrame(m,1000).elapsed,120);assert.equal(playbackFrame(m,1000).done,true);
  assert.equal(playbackFrame(m,119.9999999999999).done,true);
  assert.equal(f.timestamp,'2026-11-30T08:00:50.000Z');
});
test('timed exposure boundaries and counters preserve unknown assumptions',()=>{
  const m=buildPlayback(fixture(),'EPSG:32640','2026-11-30T12:00:00+04:00');
  assert.equal(playbackFrame(m,29).category,'sun');assert.equal(playbackFrame(m,30).category,'shade');
  const height=playbackFrame(m,75);assert.equal(height.category,'unknown');assert.equal(height.heightUnknown,true);
  assert.equal(height.sun,30);assert.equal(height.assumed,15);assert.equal(height.estimatedSun,45);assert.equal(height.unknown,15);
  const end=playbackFrame(m,120);assert.equal(end.sun,30);assert.equal(end.assumed,30);assert.equal(end.estimatedSun,60);assert.equal(end.unknown,60);
});
test('playback rejects missing, inconsistent or mismatched data',()=>{
  const r=fixture();
  assert.equal(buildPlayback({...r,fingerprint:[]},'EPSG:32640'),null);
  assert.equal(buildPlayback({...r,walking_time_s:200},'EPSG:32640'),null);
  assert.equal(buildPlayback({...r,fingerprint:r.fingerprint.map(p=>({...p,length_m:p.length_m*2}))},'EPSG:32640'),null);
  assert.equal(buildPlayback({...r,fingerprint:[{...r.fingerprint[0],start_s:2},...r.fingerprint.slice(1)]},'EPSG:32640'),null);
  assert.equal(buildPlayback(r,'EPSG:4326'),null);
  assert.equal(playbackFrame(null,1),null);
});
test('animation route respects the existing decision and feasibility limits',()=>{
  const baseline={...fixture(),walking_time_s:600,partial_modelled_unshaded_time_s:400,unmodelled_path_time_s:0,height_unknown_time_s:0};
  const alternative={...baseline,walking_time_s:630,partial_modelled_unshaded_time_s:100,geometry:{...baseline.geometry,coordinates:baseline.geometry.coordinates.slice().reverse()}};
  assert.equal(playbackRoute({baseline,alternative,status:'trade_off_uncertain',raw:{max_detour_seconds:120}}).route,alternative);
  assert.equal(playbackRoute({baseline,alternative:baseline}).route,baseline);
  assert.equal(playbackRoute({baseline,alternative,status:'no_feasible_arrival'}),null);
  assert.equal(playbackRoute({baseline,alternative,raw:{max_detour_seconds:20}}),null);
  assert.equal(playbackRoute(null),null);
});
test('night stays night and has zero sun during playback',()=>{
  const r=fixture();r.fingerprint=[{category:'night',start_s:0,duration_s:120,length_m:120}];
  const f=playbackFrame(buildPlayback(r,'EPSG:32640'),60);
  assert.equal(f.category,'night');assert.equal(f.estimatedSun,0);assert.equal(f.timestamp,null);
});
