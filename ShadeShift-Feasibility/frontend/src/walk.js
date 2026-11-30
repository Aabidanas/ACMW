import proj4 from 'proj4';
import {assumedSunTime, isHeightUnknown, minutes} from './model.js';

const districtProjection = crs => /^EPSG:326(?:0[1-9]|[1-5]\d|60)$/.test(crs) ? proj4('EPSG:4326', crs) : null;

export function hasNearbyScreeningPath(coordinate, roads, metricCRS, limit) {
  const projection = districtProjection(metricCRS);
  if (!projection || !roads) return null;
  const [x, y] = projection.forward(coordinate);
  // Allow a small numerical tolerance. The server remains authoritative about
  // exact snaps, directed connectivity and the separate mapped-path network.
  const threshold = (limit + .05) ** 2;
  return roads.features.some(({geometry}) => {
    if (geometry.type !== 'LineString') return false;
    const points = geometry.coordinates.map(point => projection.forward(point));
    for (let i = 1; i < points.length; i++) {
      const [ax, ay] = points[i - 1], [bx, by] = points[i];
      const dx = bx - ax, dy = by - ay, lengthSquared = dx * dx + dy * dy;
      const along = lengthSquared === 0 ? 0 : Math.min(1, Math.max(0, ((x - ax) * dx + (y - ay) * dy) / lengthSquared));
      if ((x - ax - along * dx) ** 2 + (y - ay - along * dy) ** 2 <= threshold) return true;
    }
    return false;
  });
}

export function longestSunnyStretch(route, metricCRS) {
  if (!route?.fingerprint?.length) return null;
  let best = null, run = null, distance = 0;
  for (const segment of route.fingerprint) {
    const assumed = isHeightUnknown(segment);
    if (assumed || segment.category === 'sun') {
      run ??= {duration_s: 0, assumed_s: 0, start_m: distance};
      run.duration_s += segment.duration_s;
      if (assumed) run.assumed_s += segment.duration_s;
      if (run.duration_s > (best?.duration_s ?? 0)) best = {...run, end_m: distance + segment.length_m};
    } else run = null;
    distance += segment.length_m;
  }
  if (!best || route.geometry?.type !== 'LineString') return best;

  // The engine measures its fingerprint in the district's projected CRS. Slice
  // at those distances, rather than interpolating longitude/latitude by time.
  const projection = districtProjection(metricCRS);
  if (!projection) return best;
  const vertices = route.geometry.coordinates;
  const projected = vertices.map(point => projection.forward(point));
  const cumulative = [0];
  for (let i = 1; i < projected.length; i++) {
    const [x, y] = projected[i], [x0, y0] = projected[i - 1];
    cumulative.push(cumulative.at(-1) + Math.hypot(x - x0, y - y0));
  }
  // Do not highlight if the fingerprint and returned line use different lengths.
  if (Math.abs(cumulative.at(-1) - distance) > .05) return best;
  const section = [];
  for (let i = 1; i < projected.length; i++) {
    const lo = cumulative[i - 1], hi = cumulative[i];
    const start = Math.max(lo, best.start_m), end = Math.min(hi, best.end_m);
    if (end <= start) continue;
    const interpolate = at => {
      const ratio = (at - lo) / (hi - lo);
      return projection.inverse(projected[i - 1].map((value, axis) => value + (projected[i][axis] - value) * ratio));
    };
    if (!section.length) section.push(start === lo ? vertices[i - 1] : interpolate(start));
    section.push(end === hi ? vertices[i] : interpolate(end));
  }
  return {...best, geometry: section.length > 1 ? {type: 'LineString', coordinates: section} : null};
}

export function sameShortestPath(original, later) {
  // Both baselines are computed by the same time-independent distance search.
  return original?.strategy === 'shortest' && later?.strategy === 'shortest'
    && original.walking_time_s === later.walking_time_s
    && JSON.stringify(original.geometry) === JSON.stringify(later.geometry);
}

export function detourMessage(baseline, alternative) {
  const first = assumedSunTime(baseline), second = assumedSunTime(alternative);
  if (first === null || second === null) return 'There isn’t enough exposure data to compare this detour.';
  const extra = alternative.walking_time_s - baseline.walking_time_s;
  const difference = first - second;
  const incomplete = baseline.unmodelled_path_time_s > .001 || alternative.unmodelled_path_time_s > .001;
  const depends = Math.abs(baseline.height_unknown_time_s - alternative.height_unknown_time_s) > .001;
  const comparable = Math.abs(difference) < 3;
  const walk = extra >= 3 ? `adds ${minutes(extra)} of walking` : 'takes about the same time to walk';
  const sun = comparable ? 'shows no measurable reduction in estimated sun' : `shows ${minutes(Math.abs(difference))} ${difference > 0 ? 'less' : 'more'} estimated sun`;
  return `The alternative ${walk} and ${sun}${incomplete ? ' on the modelled sections only' : ''}${depends ? ' under the assumed-sun rule' : ''}.`;
}
