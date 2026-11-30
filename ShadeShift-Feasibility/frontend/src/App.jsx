import React, {useEffect, useRef, useState} from 'react';
import CityMap from './Map.jsx';
import {api, LatestQueue} from './api.js';
import {minutes, clock, dubaiISO, sunRange, routeView, statusText, withinBoundary} from './model.js';

const defaults = [
  {name: 'Bus stop access point', coordinate: [55.2614374, 25.1910917]},
  {name: 'Choithrams access point', coordinate: [55.2668184, 25.1927499]},
];
function Sun({small = false}) {
  return <svg width={small ? 20 : 33} height={small ? 20 : 33} viewBox="0 0 36 36" fill="none" aria-hidden="true"><circle cx="18" cy="18" r="7" stroke="currentColor" strokeWidth="1.7"/><path d="M18 2v5m0 22v5M2 18h5m22 0h5M6.7 6.7l3.5 3.5m15.6 15.6 3.5 3.5M6.7 29.3l3.5-3.5m15.6-15.6 3.5-3.5" stroke="currentColor" strokeWidth="1.7"/></svg>;
}
function PlaceInput({label, letter, value, onChange, picking, onPick, places}) {
  const [editing, setEditing] = useState(false), [query, setQuery] = useState('');
  const filtered = places.filter(p => p.properties.name?.toLowerCase().includes(query.toLowerCase())).slice(0, 7);
  return <div className="place-field">
    <div className={`place-letter letter-${letter}`}>{letter}</div>
    <div className="place-content"><label htmlFor={`place-${letter}`}>{label}</label>
      <input id={`place-${letter}`} value={editing ? query : value?.name || ''} autoComplete="off" placeholder="Search mapped places" role="combobox"
        aria-expanded={editing} aria-controls={`places-${letter}`} onFocus={() => {setEditing(true); setQuery('');}}
        onBlur={() => setTimeout(() => setEditing(false), 150)} onChange={e => {setEditing(true); setQuery(e.target.value);}}
        onKeyDown={e => {if (e.key === 'Escape') setEditing(false);}} />
      <span className="coordinate">{value ? `${value.coordinate[1].toFixed(5)}, ${value.coordinate[0].toFixed(5)}` : 'Pick a point in Business Bay'}</span>
      {editing && <ul className="place-options" id={`places-${letter}`} aria-label={`${label} places`}>{filtered.map(p => <li key={p.properties.osm_id}>
        <button type="button" onMouseDown={e => e.preventDefault()} onClick={() => {onChange({name: p.properties.name, coordinate: p.geometry.coordinates}); setEditing(false);}}>
          <strong>{p.properties.name}</strong><span>{p.properties.kind?.replaceAll('_', ' ') || 'Mapped place'}</span>
        </button></li>)}{!filtered.length && <li className="empty-option">No mapped place found. Pick on the map.</li>}</ul>}
    </div>
    <button className={`pick-button ${picking ? 'active' : ''}`} type="button" aria-label={`Pick ${label.toLowerCase()} on map`} aria-pressed={picking} onClick={onPick} title={`Pick ${label.toLowerCase()} on map`}>
      <svg width="19" height="19" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="6" stroke="currentColor" strokeWidth="1.5"/><circle cx="12" cy="12" r="2" fill="currentColor"/><path d="M12 2v4m0 12v4M2 12h4m12 0h4" stroke="currentColor" strokeWidth="1.5"/></svg>
    </button>
  </div>;
}

function Fingerprint({route, label}) {
  const total = route.walking_time_s;
  return <div className="fingerprint-group"><div className="fingerprint-label"><span>{label}</span><span>{minutes(total)}</span></div>
    <div className="fingerprint" role="img" aria-label={`${label}: ${minutes(route.modelled_shade_time_s)} modelled shade, ${minutes(route.unknown_time_s)} unknown exposure`}>
      {route.fingerprint.map((s, i) => <span key={i} className={`segment segment-${s.category} ${s.unknown_reason === 'unmodelled_structure' ? 'structure-unknown' : ''}`}
        style={{width: `${s.duration_s / total * 100}%`}} title={`${s.unknown_reason?.replaceAll('_', ' ') || s.category}: ${minutes(s.duration_s)}`}/>)}</div></div>;
}
function JourneyResults({view, onInspectDeparture}) {
  if (!view) return null;
  const {baseline, alternative, status, uncertain, plan, raw} = view;
  const extra = baseline && alternative ? alternative.walking_time_s - baseline.walking_time_s : null;
  return <section className="results" aria-label="Journey results">
    <div className={`result-badge ${uncertain ? 'uncertain' : ''}`}>{statusText(status)}</div>
    {plan && <p className="plan-time">Leave <strong>{clock(plan.departure)}</strong> · Arrive <strong>{clock(plan.arrival)}</strong><br/><span>{minutes(plan.waiting_time_s)} waiting</span></p>}
    {baseline && <div className="route-comparison"><div><span className="route-key shortest"/> <strong>Shortest</strong><b>{minutes(baseline.walking_time_s)}</b><span>{(baseline.distance_m / 1000).toFixed(2)} km · walk</span><p>{sunRange(baseline)}<small>conditional sunlight range</small></p></div>
      {alternative && <div><span className="route-key alternative"/> <strong>{uncertain ? 'Alternative' : status === 'improvement_found' ? 'Best evaluated' : 'Selected'}</strong><b>{minutes(alternative.walking_time_s)}</b><span>{extra > .1 ? `+${minutes(extra)} walking` : 'No extra walking'}</span><p>{sunRange(alternative)}<small>conditional sunlight range</small></p></div>}</div>}
    {uncertain ? <p className="result-explanation">The ranges overlap, so less sunlight is not established. You can inspect the alternative without treating it as a recommendation.</p>
      : status === 'improvement_found' ? <p className="result-explanation">At least {minutes(raw.minimum_conditional_sun_reduction_s)} less sunlight under the mapped geometry and building model.</p>
      : status === 'partial_exposure' ? <p className="result-explanation">Some bridge or covered sections are unmodelled. Their exposure stays unknown.</p>
      : status.includes('no_feasible') ? <p className="result-explanation">Try a later arrival deadline or an earlier departure.</p>
      : <p className="result-explanation">No worthwhile improvement was established among the evaluated routes.</p>}
    {baseline && <div className="fingerprints"><h3>Journey fingerprint</h3><Fingerprint route={baseline} label="Shortest"/>{alternative && <Fingerprint route={alternative} label={uncertain ? 'Alternative' : 'Selected'}/>}
      <div className="fingerprint-legend"><span><i className="sun"/>Sun</span><span><i className="shade"/>Shade</span><span><i className="unknown"/>Unknown</span><span><i className="night"/>Night</span></div></div>}
    {alternative && <details className="quality"><summary>What’s uncertain on this journey?</summary><p>{minutes(alternative.unknown_time_s)} unknown exposure, including {minutes(alternative.unmodelled_path_time_s)} on unmodelled structures.</p>
      <p>{minutes(alternative.sidewalk_alignment_unverified_time_s)} follows road geometry with unverified sidewalk alignment. Access points are nearby graph positions; entrance connections are not included.</p>
      <p>Bounds assume mapped geometry and supplied known-building heights. They are not confidence intervals. Shade and access remain unverified.</p></details>}
    {raw.departures && <div className="departures"><h3>Compared departures</h3>{raw.departures.map(d => <button key={d.departure} type="button" disabled={!d.sun_time_bounds_s}
      onClick={() => onInspectDeparture(d.departure)}><span>{clock(d.departure)}</span><span>{d.sun_time_bounds_s ? `${(d.sun_time_bounds_s.lower / 60).toFixed(1)}–${(d.sun_time_bounds_s.upper / 60).toFixed(1)} min sun` : statusText(d.status)}</span></button>)}</div>}
  </section>;
}

export default function App() {
  const [coverage, setCoverage] = useState(null), [context, setContext] = useState(null), [buildings, setBuildings] = useState(null);
  const [bootError, setBootError] = useState(''), [origin, setOrigin] = useState(defaults[0]), [destination, setDestination] = useState(defaults[1]);
  const [date, setDate] = useState('2026-11-30'), [time, setTime] = useState('12:00'), [travelMode, setTravelMode] = useState('depart');
  const [deadline, setDeadline] = useState('12:30'), [wait, setWait] = useState(10), [detour, setDetour] = useState(2), [network, setNetwork] = useState('screening');
  const [picking, setPicking] = useState(null), [pickError, setPickError] = useState(''), [showUnknown, setShowUnknown] = useState(false);
  const [shadows, setShadows] = useState(null), [shadowStatus, setShadowStatus] = useState('Loading district…'), [shadowError, setShadowError] = useState('');
  const [view, setView] = useState(null), [journeyLoading, setJourneyLoading] = useState(false), [journeyError, setJourneyError] = useState('');
  const [autoPlan, setAutoPlan] = useState(false), [planNonce, setPlanNonce] = useState(0), [fitToken, setFitToken] = useState(0), [about, setAbout] = useState(false);
  const queue = useRef(new LatestQueue()), dialog = useRef(null);
  useEffect(() => {
    let active = true;
    (async () => {
      const c = await api('/api/coverage');
      const m = await api('/api/map-context');
      const b = await api('/api/buildings');
      if (active) {setCoverage(c); setContext(m); setBuildings(b);}
    })().catch(e => active && setBootError(e.message));
    return () => {active = false; queue.current.invalidate('shadow'); queue.current.invalidate('journey');};
  }, []);

  useEffect(() => {
    queue.current.invalidate('shadow'); setShadows(null); setShadowError('');
    if (!coverage) return;
    setShadowStatus('Updating shadows…');
    const timer = setTimeout(() => {
      let iso;
      try {iso = dubaiISO(date, time);} catch (e) {setShadowError(e.message); return;}
      queue.current.submit('shadow', () => api(`/api/shadows?${new URLSearchParams({timestamp: iso})}`), result => {
        setShadows(result); setShadowStatus(result.state === 'night' ? 'Night · no direct sunlight' : `Shadows at ${clock(result.solar.timestamp)} UAE`);
      }, e => {setShadowError(e.message); setShadowStatus('Shadows unavailable for this time');});
    }, 550);
    return () => {clearTimeout(timer); queue.current.invalidate('shadow');};
  }, [coverage, date, time]);

  useEffect(() => {
    queue.current.invalidate('journey'); setView(null); setJourneyError(''); setJourneyLoading(false);
    if (!autoPlan || !coverage || !origin || !destination) return;
    setJourneyLoading(true);
    const timer = setTimeout(() => {
      let body;
      try {
        body = {origin: origin.coordinate, destination: destination.coordinate, mode: network, max_detour_seconds: Number(detour) * 60};
        if (travelMode === 'arrive') Object.assign(body, {earliest_departure: dubaiISO(date, time), arrival_deadline: dubaiISO(date, deadline), max_wait_seconds: Number(wait) * 60});
        else body.departure = dubaiISO(date, time);
      } catch (e) {setJourneyError(e.message); setJourneyLoading(false); return;}
      queue.current.submit('journey', () => api(travelMode === 'arrive' ? '/api/departures/optimise' : '/api/routes/compare', body), result => {
        setView(routeView(result, travelMode === 'arrive')); setJourneyLoading(false);
      }, e => {setJourneyError(e.message); setJourneyLoading(false);});
    }, 850);
    return () => {clearTimeout(timer); queue.current.invalidate('journey');};
  }, [coverage, origin, destination, date, time, travelMode, deadline, wait, detour, network, autoPlan, planNonce]);
  useEffect(() => {if (about) dialog.current?.showModal(); else dialog.current?.close();}, [about]);

  function pick(coordinate) {
    if (!coverage || !picking) return;
    if (!withinBoundary(coordinate, coverage.boundary.geometry)) {setPickError('Choose a point inside the dashed Business Bay boundary.'); return;}
    const value = {name: picking === 'origin' ? 'Selected start' : 'Selected destination', coordinate};
    (picking === 'origin' ? setOrigin : setDestination)(value); setPicking(null); setPickError('');
  }
  const minuteOfDay = Number(time.split(':')[0]) * 60 + Number(time.split(':')[1]);
  const changeMinute = value => setTime(`${String(Math.floor(value / 60)).padStart(2, '0')}:${String(value % 60).padStart(2, '0')}`);
  const places = context?.places.features || [];
  return <div className="app-shell">
    <header className="app-header"><a className="brand" href="/" aria-label="ShadeShift home"><Sun/><span>shadeshift<span className="brand-dot">.</span></span></a>
      <div className="header-location"><span className="location-icon">◉</span> Business Bay <span className="muted">/ Dubai</span></div>
      <button type="button" className="about-button" onClick={() => setAbout(true)}>How it works <span aria-hidden="true">＋</span></button></header>
    <main className="workspace"><aside className="journey-panel" aria-label="Journey planner"><div className="panel-intro"><span className="eyebrow">A DIFFERENT WAY THROUGH THE CITY</span><h1>Follow the shade.</h1><p>Compare a little extra walking<br/>with a different sunlight journey.</p></div>
      <form onSubmit={e => {e.preventDefault(); setAutoPlan(true); setPlanNonce(n => n + 1);}}>
        <div className="places">
          <PlaceInput letter="A" label="From" value={origin} onChange={setOrigin} places={places} picking={picking === 'origin'} onPick={() => {setPicking(picking === 'origin' ? null : 'origin'); setPickError('');}}/>
          <div className="swap-row"><span/><button type="button" onClick={() => {setOrigin(destination); setDestination(origin);}} aria-label="Swap origin and destination">⇅</button></div>
          <PlaceInput letter="B" label="To" value={destination} onChange={setDestination} places={places} picking={picking === 'destination'} onPick={() => {setPicking(picking === 'destination' ? null : 'destination'); setPickError('');}}/>
        </div>
        <p className="field-note">Search a mapped place or use the target to pick on the map.</p>
        <fieldset className="mode-switch"><legend className="sr-only">Journey timing</legend><button type="button" className={travelMode === 'depart' ? 'selected' : ''} aria-pressed={travelMode === 'depart'} onClick={() => setTravelMode('depart')}>Depart at</button><button type="button" className={travelMode === 'arrive' ? 'selected' : ''} aria-pressed={travelMode === 'arrive'} onClick={() => setTravelMode('arrive')}>Arrive by</button></fieldset>
        <div className="time-fields"><label>Date<input aria-label="Journey date" type="date" required value={date} onInput={e => setDate(e.target.value)} onChange={e => setDate(e.target.value)}/></label><label>{travelMode === 'arrive' ? 'Earliest departure' : 'Departure'}<input aria-label="Departure time" type="time" required value={time} onInput={e => setTime(e.target.value)} onChange={e => setTime(e.target.value)}/></label></div>
        {travelMode === 'arrive' && <div className="time-fields"><label>Arrive before<input aria-label="Arrival deadline" type="time" required value={deadline} onInput={e => setDeadline(e.target.value)} onChange={e => setDeadline(e.target.value)}/></label><label>Max waiting<select aria-label="Maximum waiting" value={wait} onChange={e => setWait(Number(e.target.value))}>{[0, 5, 10, 15, 20, 30, 60].map(n => <option key={n} value={n}>{n} min</option>)}</select></label></div>}
        <div className="detour-label"><label htmlFor="detour">Extra walking, at most</label><strong>{detour} min</strong></div><input id="detour" className="detour-slider" type="range" min="0" max="10" step="1" value={detour} onChange={e => setDetour(Number(e.target.value))}/>
        <details className="routing-options"><summary>Routing options</summary><label>Mapped network<select value={network} onChange={e => setNetwork(e.target.value)}><option value="screening">All eligible mapped paths</option><option value="mapped_paths">Separate pedestrian paths only</option></select></label><p>Separate paths are incompletely mapped. All paths may include road centre lines.</p></details>
        <button type="submit" className="find-button" disabled={!coverage || journeyLoading}>{journeyLoading ? <><span className="spinner"/> Comparing journeys…</> : <><Sun small/> Find my route</>}</button>
        <p className="timezone-note">All times UAE · UTC+4{autoPlan && ' · Updates with your choices'}</p>
      </form>
      {bootError && <div className="error-card" role="alert"><strong>Couldn’t load the district</strong><p>{bootError}</p><button onClick={() => location.reload()}>Try again</button></div>}
      {journeyError && <div className="error-card" role="alert"><strong>This journey isn’t available</strong><p>{journeyError}</p></div>}
      {journeyLoading && <div className="loading-card" role="status">Calculating along your walk. This can take a few seconds; previous results have been cleared.</div>}
      <JourneyResults view={view} onInspectDeparture={iso => {setTime(clock(iso)); setTravelMode('depart');}}/>
      {!view && !journeyLoading && !journeyError && <div className="start-note"><span className="mini-sun"><Sun small/></span><div><strong>The city changes.<br/>So should your route.</strong><p>Building shadows shift as you walk. Explore the time of day, then compare your journey.</p></div></div>}
      <footer className="panel-footer">Sunlight planning prototype.<br/>Heights, sidewalk positions and access are unverified.</footer>
    </aside>
    <section className="map-panel" aria-label="Living map"><CityMap coverage={coverage} context={context} buildings={buildings} shadows={shadows} origin={origin} destination={destination} picking={picking} onPick={pick} view={view} showUnknown={showUnknown} fitToken={fitToken}/>
      <div className="map-heading"><span className="eyebrow">YOUR LIVING MAP</span><h2>Business Bay<span>Dubai, United Arab Emirates</span></h2><span className="map-coverage">{coverage ? `${coverage.metadata.summary.boundary_area_km2.toFixed(2)} km² mapped district` : 'Loading district…'}</span></div>
      <div className="map-actions"><button type="button" title="Fit district" aria-label="Fit Business Bay district" onClick={() => setFitToken(n => n + 1)}>⌗</button><span className="north" title="North up">N<span>◇</span></span></div>
      {picking && <div className="pick-notice" role="status">Click to set your {picking === 'origin' ? 'start' : 'destination'}.<button onClick={() => setPicking(null)}>Cancel</button></div>}
      {pickError && <div className="map-error" role="alert">{pickError}</div>}
      {shadowError && <div className="map-error shadow-error" role="status">{shadowError} Choose another time.</div>}
      <div className="map-legend"><span><i className="shade"/>Modelled shade</span><span><i className="building"/>Buildings</span><span><i className="route-dash"/>Shortest</span><span><i className="route-line"/>Alternative / selected</span><label><input type="checkbox" checked={showUnknown} onChange={e => setShowUnknown(e.target.checked)}/>Unknown height influence</label></div>
      <div className="sun-dial"><div className="dial-top"><div className="dial-label"><Sun small/><span>THE SUN DIAL</span></div><span className="shadow-status" aria-live="polite">{shadowStatus}</span><strong>{time}<small>UAE</small></strong></div>
        <input type="range" aria-label="Sun dial time" min="360" max="1080" step="5" value={Math.min(1080, Math.max(360, minuteOfDay))} onChange={e => changeMinute(Number(e.target.value))}/>
        <div className="dial-ticks"><span>06:00</span><span>09:00</span><span>12:00</span><span>15:00</span><span>18:00</span></div><p>Move through the day. Watch the building shadows change.</p></div>
      <div className="map-credit">Local vector map · OSM + GBA · No live map tiles</div>
    </section></main>
    <dialog ref={dialog} className="about-dialog" onClose={() => setAbout(false)}><button className="close-dialog" onClick={() => setAbout(false)} aria-label="Close explanation">×</button><span className="eyebrow">SHADE, WITH CONTEXT</span><h2>A model of a moving city.</h2><p>ShadeShift combines real mapped buildings, height sources, a pedestrian graph and the sun’s position to compare walking journeys through Business Bay.</p><h3>What the colours mean</h3><p>Green shows predicted building shade. Grey influence areas mean building information is unresolved; they are not predicted shade. Route fingerprints separate sun, shade, unknown and night.</p><h3>Know what’s still unknown</h3><p>Sunlight ranges depend on the mapped route and supplied heights. They are not confidence intervals. Overlapping ranges do not establish an improvement. Bridge geometry, sidewalks and public access remain unverified; this prototype is not turn-by-turn navigation or medical safety guidance.</p><p>Map selections use nearby graph access points. Connections to actual entrances are not included. Low sun below 25° is outside the building-buffer model; night is handled separately.</p><p className="source-note">© OpenStreetMap contributors · ODbL. GlobalBuildingAtlas, Zhu et al. 2025 · CC BY-NC 4.0 estimated heights. Mixed derived-data redistribution remains unresolved; local prototype.</p><a href="/docs" target="_blank" rel="noreferrer">Explore the data API</a></dialog>
  </div>;
}
