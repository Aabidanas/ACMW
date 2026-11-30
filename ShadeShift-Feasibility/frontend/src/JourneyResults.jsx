import React from 'react';
import {arrivalText, assumedSunTime, clock, isHeightUnknown, minutes, statusText, sunRange} from './model.js';
import {detourMessage} from './walk.js';

export const sunAssumption = 'Assumed sun exposure where building heights are unknown.';
export const isUnsupportedDaylight = code => code === 'unsupported_low_sun' || code === 'unsupported_cache_boundary';

function Fingerprint({route, label}) {
  return <div className="fingerprint-group">
    <div className="fingerprint-label"><span>{label}</span><span>{minutes(route.walking_time_s)}</span></div>
    <div className="fingerprint" role="img" aria-label={`${label}: ${minutes(assumedSunTime(route))} estimated sun, including ${minutes(route.height_unknown_time_s)} assumed sun; ${minutes(route.unmodelled_path_time_s)} on unmodelled paths`}>
      {route.fingerprint.map((segment, i) => {
        const assumed = isHeightUnknown(segment);
        return <span key={i} className={`segment segment-${assumed ? 'sun' : segment.category}${assumed ? ' assumed-sun' : ''}`}
          style={{width: `${segment.duration_s / route.walking_time_s * 100}%`}}
          title={`${assumed ? 'Assumed sun (building height unknown)' : segment.unknown_reason?.replaceAll('_', ' ') || segment.category}: ${minutes(segment.duration_s)}`}/>;
      })}
    </div>
  </div>;
}

function RouteSummary({route, label, routeKey, date, caption, stretch, showingStretch, onShowStretch}) {
  const estimate = assumedSunTime(route);
  return <div><span className={`route-key ${routeKey}`}/> <strong>{label}</strong>
    <b>{minutes(route.walking_time_s)}</b><span>{caption}</span>
    {route.arrival && <small>Estimated arrival: <time dateTime={route.arrival}>{arrivalText(route.arrival, date)}</time></small>}
    {estimate !== null && <p>{minutes(estimate)}<small>Estimated sun{route.unmodelled_path_time_s > 0 && ' (modelled sections only)'} · {minutes(route.height_unknown_time_s)} assumed</small></p>}
    <small>API conditional sun range: {sunRange(route)}</small>
    {stretch ? <>
      <small>Longest sunny stretch: <strong>{minutes(stretch.duration_s)}</strong> · {minutes(stretch.assumed_s)} assumed</small>
      {stretch.geometry && <button type="button" className="small-action" aria-pressed={showingStretch} onClick={onShowStretch}>{showingStretch ? 'Hide stretch' : 'Show stretch'}</button>}
    </> : <small>No sunny stretch in the evaluated sections.</small>}
  </div>;
}

function TimeComparison({comparison, onCompare, onToggleShadows, date}) {
  const rows = comparison?.rows;
  const delta = rows && assumedSunTime(rows[1].route) - assumedSunTime(rows[0].route);
  return <section className="time-comparison" aria-label="Same walk at two times">
    <h3>Same shortest walk, ten minutes later</h3>
    {!rows && <button type="button" className="small-action" disabled={comparison?.loading} onClick={onCompare}>
      {comparison?.loading ? 'Checking the same path…' : 'Compare 10 minutes later'}
    </button>}
    {comparison?.error && <p role="status">{comparison.error}</p>}
    {rows && <>
      <table><thead><tr><th>Leave</th><th>Arrive</th><th>Estimated sun</th></tr></thead>
        <tbody>{rows.map(({departure, route}) => <tr key={departure}>
          <td>{arrivalText(departure, date)}</td><td>{arrivalText(route.arrival, date)}</td>
          <td>{minutes(assumedSunTime(route))}<small>{minutes(route.height_unknown_time_s)} assumed</small></td>
        </tr>)}</tbody>
      </table>
      <p>{Math.abs(delta) < 3 ? 'About the same estimated sun.' : `Leaving later gives ${minutes(Math.abs(delta))} ${delta > 0 ? 'more' : 'less'} estimated sun.`}
        {rows.some(({route}) => route.unmodelled_path_time_s > .001) && ' Modelled sections only.'} Both results use the same path.</p>
      <div className="compare-maps">{rows.map(({departure, shadows}, index) =>
        <button key={departure} type="button" className="small-action" disabled={!shadows} aria-pressed={comparison.mapIndex === index}
          onClick={() => onToggleShadows(index)}>{clock(departure)} shadows</button>)}</div>
      {rows.some(row => !row.shadows) && <p>One shadow snapshot was unavailable; the walking estimates are shown above.</p>}
    </>}
  </section>;
}

export default function JourneyResults({view, date, minimumSun, onInspectDeparture, stretches, stretchKey, onToggleStretch, comparison, onCompare, onToggleShadows}) {
  if (!view) return null;
  const {baseline, alternative, status, uncertain, plan, raw} = view;
  const extra = baseline && alternative ? alternative.walking_time_s - baseline.walking_time_s : null;
  const alternativeLabel = status === 'improvement_found' ? 'Best evaluated' : 'Evaluated alternative';
  const qualityRoute = alternative || baseline;
  const selectedArrival = raw.earliest_shortest_baseline?.arrival;
  return <section className="results" aria-label="Journey results">
    <div className={`result-badge ${uncertain ? 'uncertain' : ''}`}>{statusText(status)}</div>
    {raw.arrival_deadline && <p className="plan-time">Your deadline: <strong>{arrivalText(raw.arrival_deadline, date)} UAE</strong></p>}
    {selectedArrival && <p className="plan-time">Estimated shortest arrival at earliest departure: <strong>{arrivalText(selectedArrival, date)}</strong>.</p>}
    {plan && <p className="plan-time">{uncertain ? 'Option evaluated' : 'Recommended departure'}: <strong>{clock(plan.departure)}</strong> · Estimated arrival <strong>{arrivalText(plan.arrival, date)}</strong><br/><span>{minutes(plan.waiting_time_s)} waiting</span></p>}
    {baseline && <div className="route-comparison">
      <RouteSummary route={baseline} label="Shortest" routeKey="shortest" date={date} caption={`${(baseline.distance_m / 1000).toFixed(2)} km · walk`}
        stretch={stretches.shortest} showingStretch={stretchKey === 'shortest'} onShowStretch={() => onToggleStretch('shortest')}/>
      {alternative && <RouteSummary route={alternative} label={alternativeLabel} routeKey="alternative" date={date} caption={extra > .1 ? `+${minutes(extra)} walking` : 'No extra walking'}
        stretch={stretches.alternative} showingStretch={stretchKey === 'alternative'} onShowStretch={() => onToggleStretch('alternative')}/>}
    </div>}
    {baseline && <p className="result-explanation">{sunAssumption} Unmodelled paths stay unknown and are excluded from the estimate.</p>}
    {baseline && alternative && <p className="result-explanation">{detourMessage(baseline, alternative)}</p>}
    {status === 'trade_off_uncertain' && <p className="result-explanation">The API ranges overlap, so the model can’t establish which route gets less sun.</p>}
    {status === 'departure_trade_off_uncertain' && <p className="result-explanation">The search found an option to inspect. It couldn’t establish a benefit from changing the departure or route.</p>}
    {status === 'improvement_found' && <p className="result-explanation">At least {minutes(raw.minimum_conditional_sun_reduction_s)} less sunlight within the model’s conditional bounds.</p>}
    {status === 'no_improvement' && !alternative && <p className="result-explanation">No worthwhile improvement was established within the detour budget.</p>}
    {status === 'recommendation_found' && <p className="result-explanation">This plan meets the deadline and has the best score among the evaluated departures, balancing sun exposure with waiting.</p>}
    {baseline && <div className="fingerprints"><h3>Journey fingerprint</h3><Fingerprint route={baseline} label="Shortest"/>
      {alternative && <Fingerprint route={alternative} label={alternativeLabel}/>}
      <div className="fingerprint-legend"><span><i className="sun"/>Modelled sun</span><span><i className="assumed-sun"/>Assumed sun</span><span><i className="shade"/>Shade</span><span><i className="unknown"/>Unmodelled</span><span><i className="night"/>Night</span></div>
    </div>}
    {baseline && <TimeComparison comparison={comparison} onCompare={onCompare} onToggleShadows={onToggleShadows} date={date}/>}
    {qualityRoute && <details className="quality"><summary>What’s uncertain on this journey?</summary>
      <p>{minutes(qualityRoute.sidewalk_alignment_unverified_time_s)} follows road geometry with unverified sidewalk alignment. Connections to actual entrances are not included.</p>
      <p>Bounds assume mapped geometry and supplied known-building heights. Shade and access remain unverified.</p>
    </details>}
    {raw.departures?.some(d => isUnsupportedDaylight(d.status)) && <p className="result-explanation">Some departures could not be evaluated. Daylight samples need solar elevation of at least {minimumSun}°. Try another earliest departure or deadline.</p>}
    {raw.departures && <div className="departures"><h3>Compared departures</h3>{raw.departures.map(d => <button key={d.departure} type="button" disabled={!d.sun_time_bounds_s}
      onClick={() => onInspectDeparture(d.departure)}><span>{clock(d.departure)}</span><span>{d.sun_time_bounds_s ? `${sunRange(d)} sun range` : statusText(d.status)}</span></button>)}</div>}
  </section>;
}
