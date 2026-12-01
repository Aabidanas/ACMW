export const minutes = seconds => Number.isFinite(seconds) ? `${(seconds / 60).toFixed(1)} min` : 'Unknown';
export function sunlightTimeNotice({night=false,unsupported=false,duringWalk=false,time=''}) {
  if(unsupported)return {kind:'low-sun',title:duringWalk?'Sun too low during this walk':'Sun too low for shade routing',
    message:duringWalk?'This walk reaches a time our shadow model cannot support. Choose another departure time to compare shaded routes.'
      :`At ${time} UAE, the sun is too low for our shadow model. Choose a time closer to midday to compare shaded routes.`};
  if(night)return {kind:'night',title:'No direct sunlight at this time',
    message:`It’s nighttime at ${time} UAE. Shade cannot reduce direct sunlight now. You can still calculate the shortest walk, or choose a daylight time.`};
  return null;
}
const dubaiFormatter = new Intl.DateTimeFormat('en-GB', {
  timeZone: 'Asia/Dubai', year: 'numeric', month: '2-digit', day: '2-digit',
  hour: '2-digit', minute: '2-digit', hourCycle: 'h23',
});
export function dubaiFields(instant = new Date()) {
  const {year, month, day, hour, minute} = Object.fromEntries(
    dubaiFormatter.formatToParts(new Date(instant)).map(({type, value}) => [type, value]),
  );
  return {date: `${year}-${month}-${day}`, time: `${hour}:${minute}`};
}
export const clock = iso => iso ? dubaiFields(iso).time : '—';
export function arrivalText(iso, journeyDate) {
  const {date, time} = dubaiFields(iso);
  return date === journeyDate ? time : `${time} (${date})`;
}
export function dubaiISO(date, time) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || !/^(?:[01]\d|2[0-3]):[0-5]\d$/.test(time)) throw new Error('Choose a valid date and time.');
  const calendar = new Date(`${date}T00:00:00Z`);
  if (!Number.isFinite(calendar.getTime()) || calendar.toISOString().slice(0, 10) !== date) throw new Error('Choose a valid date and time.');
  return `${date}T${time}:00+04:00`;
}
export function instantInDubai(instant) {
  return new Date(new Date(instant).getTime() + 4 * 60 * 60 * 1000).toISOString().replace('Z', '+04:00');
}
export function sameDayDeadline(date, departure, deadline) {
  const arrivalDeadline = dubaiISO(date, deadline);
  if (arrivalDeadline <= departure) throw new Error('The arrival deadline must be after the earliest departure on the selected date.');
  return arrivalDeadline;
}
export function journeyQuery({origin, destination, date, time, instant, deadline, wait, network, detour}) {
  const departure = instant ? instantInDubai(instant) : dubaiISO(date, time);
  const body = {origin, destination, mode: network, max_detour_seconds: detour * 60};
  if (!deadline) return {path: '/api/routes/compare', body: {...body, departure}, optimisation: false};
  return {
    path: '/api/departures/optimise',
    body: {...body, earliest_departure: departure, arrival_deadline: sameDayDeadline(date, departure, deadline), max_wait_seconds: wait * 60},
    optimisation: true,
  };
}
export const isHeightUnknown = segment => segment.category === 'unknown' && segment.unknown_reason === 'unresolved_building_influence';
export function assumedSunTime(route) {
  return Number.isFinite(route?.partial_modelled_unshaded_time_s) ? route.partial_modelled_unshaded_time_s : null;
}
export function sunRange(route) {
  const b = route?.sun_time_bounds_s;
  return b ? `${(b.lower / 60).toFixed(1)}–${(b.upper / 60).toFixed(1)} min` : 'Unknown';
}
function evaluatedAlternative(result) {
  if (result.comparison_certainty !== 'same_route') return result.recommendation || result.candidate_for_review;
  return result.candidates?.filter(route => route !== result.baseline && route.strategy !== 'shortest')
    .sort((a, b) => a.sun_time_bounds_s.upper - b.sun_time_bounds_s.upper || a.walking_time_s - b.walking_time_s)[0];
}
export function routeView(result, isDeparture = false) {
  if (!result) return null;
  if (isDeparture) {
    const plan = result.recommendation || result.candidate_for_review;
    return {status: result.status, baseline: plan?.same_departure_baseline || result.earliest_shortest_baseline,
      alternative: plan?.comparison_certainty !== 'same_route' ? plan?.route : null,
      uncertain: result.status === 'departure_trade_off_uncertain', plan, raw: result,
      routeDeparture: plan?.departure || result.earliest_departure};
  }
  return {status: result.status, baseline: result.baseline,
    alternative: evaluatedAlternative(result), uncertain: result.status === 'trade_off_uncertain', raw: result, routeDeparture: result.departure};
}
export function statusText(status) {
  return ({trade_off_uncertain: 'No route recommendation', departure_trade_off_uncertain: 'No departure recommendation',
    improvement_found: 'Modelled improvement', partial_exposure: 'Partial exposure available', no_improvement: 'Keep the shortest route',
    recommendation_found: 'Departure plan found', no_feasible_arrival: 'Arrival deadline cannot be met',
    no_feasible_departure: 'No departure found for this window', unsupported_low_sun: 'Unsupported daylight',
    unsupported_cache_boundary: 'Near the daylight limit'})[status] || 'Journey comparison';
}
export function buildingName(properties) {
  return properties.name_en?.trim() || properties.name?.trim() || 'Building name unavailable';
}
export function withinBoundary(coordinate, geometry) {
  const ringContains = ring => {
    let inside = false;
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      const [xi, yi] = ring[i], [xj, yj] = ring[j];
      if ((yi > coordinate[1]) !== (yj > coordinate[1]) && coordinate[0] < (xj - xi) * (coordinate[1] - yi) / (yj - yi) + xi) inside = !inside;
    }
    return inside;
  };
  const polys = geometry.type === 'Polygon' ? [geometry.coordinates] : geometry.coordinates;
  return polys.some(poly => ringContains(poly[0]) && !poly.slice(1).some(ringContains));
}
