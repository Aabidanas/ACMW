import proj4 from 'proj4';
import {assessWalkingTradeoff} from './walk.js';

export function playbackRoute(view) {
  if (!view) return null;
  const decision = assessWalkingTradeoff(view.baseline, view.alternative, {...view.raw, status:view.status}).decision;
  if (decision === 'unavailable') return null;
  return decision === 'worthwhile' ? {route:view.alternative,label:'Alternative · estimated'}
    : view.baseline ? {route:view.baseline,label:'Shortest route'} : null;
}

// Use the engine's metric geometry and timed fingerprint, never screen pixels.
export function buildPlayback(route, metricCRS, departure) {
  if (route?.geometry?.type !== 'LineString' || !route.fingerprint?.length
    || !/^EPSG:326(?:0[1-9]|[1-5]\d|60)$/.test(metricCRS)
    || !Number.isFinite(route.walking_time_s) || route.walking_time_s <= 0) return null;
  try {
    const projection = proj4('EPSG:4326',metricCRS);
    const vertices = route.geometry.coordinates;
    if (vertices.length < 2 || vertices.some(p => p.length < 2 || !p.every(Number.isFinite))) return null;
    const points = vertices.map(p => projection.forward(p));
    const distances = [0];
    for (let i=1;i<points.length;i++) distances.push(distances.at(-1)+Math.hypot(points[i][0]-points[i-1][0],points[i][1]-points[i-1][1]));
    if (!(distances.at(-1)>0)) return null;
    let elapsed=0,distance=0,sun=0,assumed=0,unknown=0;
    const segments=[];
    for (const part of route.fingerprint) {
      if (![part.start_s,part.duration_s,part.length_m].every(Number.isFinite)
        || part.duration_s<=0 || part.length_m<0 || Math.abs(part.start_s-elapsed)>.05) return null;
      const category=['sun','shade','night','unknown'].includes(part.category)?part.category:'unknown';
      const heightUnknown=category==='unknown' && part.unknown_reason==='unresolved_building_influence';
      segments.push({...part,category,heightUnknown,start:elapsed,distance,sun,assumed,unknown});
      elapsed+=part.duration_s;distance+=part.length_m;
      if(category==='sun') sun+=part.duration_s;
      if(heightUnknown) assumed+=part.duration_s;
      if(category==='unknown') unknown+=part.duration_s;
    }
    if (Math.abs(elapsed-route.walking_time_s)>.05 || Math.abs(distance-distances.at(-1))>.1) return null;
    return {projection,points,vertices,distances,segments,duration:elapsed,distance,
      hasUnmodelled:segments.some(p=>p.category==='unknown' && !p.heightUnknown),
      departure:Number.isFinite(Date.parse(departure))?Date.parse(departure):null};
  } catch { return null; }
}

export function playbackFrame(model, seconds) {
  if (!model || !Number.isFinite(seconds)) return null;
  // Native range controls can round a fractional maximum by a few ulps.
  const elapsed=seconds>=model.duration-.001?model.duration:Math.max(0,Math.min(model.duration,seconds));
  const part=model.segments.find(p=>elapsed<p.start+p.duration_s) || model.segments.at(-1);
  const inPart=Math.max(0,Math.min(part.duration_s,elapsed-part.start));
  const distance=part.distance+part.length_m*inPart/part.duration_s;
  let index=1;
  while (index<model.distances.length-1 && model.distances[index]<distance) index++;
  const span=model.distances[index]-model.distances[index-1];
  const ratio=span>0?Math.max(0,Math.min(1,(distance-model.distances[index-1])/span)):0;
  const coordinate=elapsed===model.duration?model.vertices.at(-1):elapsed===0?model.vertices[0]
    : model.projection.inverse(model.points[index-1].map((n,axis)=>n+(model.points[index][axis]-n)*ratio));
  const sun=part.sun+(part.category==='sun'?inPart:0);
  const assumed=part.assumed+(part.heightUnknown?inPart:0);
  return {coordinate,elapsed,distance,category:part.category,heightUnknown:part.heightUnknown,
    sun,assumed,estimatedSun:sun+assumed,unknown:part.unknown+(part.category==='unknown'?inPart:0),
    timestamp:model.departure===null?null:new Date(model.departure+elapsed*1000).toISOString(),
    done:elapsed>=model.duration};
}

export const playbackTime = seconds => `${Math.floor(Math.max(0,seconds)/60)}:${String(Math.floor(Math.max(0,seconds)%60)).padStart(2,'0')}`;
