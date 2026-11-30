export const minutes = seconds => Number.isFinite(seconds) ? `${(seconds / 60).toFixed(1)} min` : 'Unknown';
export const clock = iso => iso ? new Date(iso).toLocaleTimeString('en-GB', {timeZone: 'Asia/Dubai', hour: '2-digit', minute: '2-digit'}) : '—';
export function dubaiISO(date, time) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || !/^\d{2}:\d{2}$/.test(time)) throw new Error('Choose a valid date and time.');
  return `${date}T${time}:00+04:00`;
}
export function sunRange(route) {
  const b = route?.sun_time_bounds_s;
  return b ? `${(b.lower / 60).toFixed(1)}–${(b.upper / 60).toFixed(1)} min` : 'Unknown';
}
export function routeView(result, isDeparture = false) {
  if (!result) return null;
  if (isDeparture) {
    const plan = result.recommendation || result.candidate_for_review;
    return {status: result.status, baseline: plan?.same_departure_baseline,
      alternative: plan?.route, uncertain: result.status === 'departure_trade_off_uncertain', plan, raw: result};
  }
  return {status: result.status, baseline: result.baseline,
    alternative: result.recommendation || result.candidate_for_review,
    uncertain: result.status === 'trade_off_uncertain', raw: result};
}
export function statusText(status) {
  return ({trade_off_uncertain: 'Trade-off uncertain', departure_trade_off_uncertain: 'Departure trade-off uncertain',
    improvement_found: 'Modelled improvement', partial_exposure: 'Partial exposure available', no_improvement: 'Keep the shortest route',
    recommendation_found: 'Departure plan found', no_feasible_arrival: 'Arrival deadline cannot be met',
    no_feasible_departure: 'No departure fits this window'})[status] || 'Journey comparison';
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
