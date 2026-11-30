import React, {useEffect, useMemo, useRef, useState} from 'react';
import CityMap from './Map.jsx';
import JourneyResults, {isUnsupportedDaylight, sunAssumption} from './JourneyResults.jsx';
import {api, LatestQueue} from './api.js';
import {arrivalText, assumedSunTime, clock, dubaiFields, dubaiISO, instantInDubai, journeyQuery, routeView, withinBoundary} from './model.js';
import {districtPlaces, searchPlaces} from './places.js';
import {hasNearbyScreeningPath, longestSunnyStretch, sameShortestPath} from './walk.js';

const example = {origin: 'place:13950306651', destination: 'place:6513845885', date: '2026-11-30', time: '12:00'};
const shadowPath = timestamp => `/api/shadows?${new URLSearchParams({timestamp})}`;

function Sun({small = false}) {
  return <svg width={small ? 20 : 33} height={small ? 20 : 33} viewBox="0 0 36 36" fill="none" aria-hidden="true"><circle cx="18" cy="18" r="7" stroke="currentColor" strokeWidth="1.7"/><path d="M18 2v5m0 22v5M2 18h5m22 0h5M6.7 6.7l3.5 3.5m15.6 15.6 3.5 3.5M6.7 29.3l3.5-3.5m15.6-15.6 3.5-3.5" stroke="currentColor" strokeWidth="1.7"/></svg>;
}

function PlaceInput({label, letter, value, onChange, picking, onPick, places, access}) {
  const [editing, setEditing] = useState(false), [query, setQuery] = useState('');
  const input = useRef(null);
  const filtered = useMemo(() => editing ? searchPlaces(places, query) : [], [places, query, editing]);
  const select = place => {input.current.focus(); onChange(place); setEditing(false);};
  return <div className="place-field">
    <div className={`place-letter letter-${letter}`}>{letter}</div>
    <div className="place-content" onBlur={e => {if (!e.currentTarget.contains(e.relatedTarget)) setEditing(false);}}>
      <label htmlFor={`place-${letter}`}>{label}</label>
      <input ref={input} id={`place-${letter}`} value={editing ? query : value?.name || ''} autoComplete="off" placeholder="Search buildings or places"
        aria-controls={editing && query.trim() ? `places-${letter}` : undefined} onFocus={() => {setEditing(true); setQuery('');}}
        onChange={e => {setEditing(true); setQuery(e.target.value);}}
        onKeyDown={e => {
          if (e.key === 'Escape') setEditing(false);
          if (editing && e.key === 'Enter' && !e.nativeEvent.isComposing) {e.preventDefault(); if (filtered[0]) select(filtered[0]);}
        }}/>
      <span className="coordinate">{value ? `${value.coordinate[1].toFixed(5)}, ${value.coordinate[0].toFixed(5)}` : 'Search or pick a point in Business Bay'}</span>
      {Number.isFinite(access?.off_network_distance_m) && access.off_network_distance_m >= 1 &&
        <span className="coordinate">Walking access point {Math.round(access.off_network_distance_m)} m away</span>}
      {editing && query.trim() && <ul className="place-options" id={`places-${letter}`} aria-label={`${label} places`}>
        {filtered.map(place => <li key={place.id}>
          <button type="button" onMouseDown={e => e.preventDefault()} onClick={() => select(place)}>
            <strong dir="auto">{place.name}</strong><span>{place.detail}</span>
            {place.names.length > 1 && <span dir="auto">{place.names.slice(1).join(' · ')}</span>}
          </button>
        </li>)}
        {!filtered.length && <li className="empty-option">No matches in Business Bay. Pick a point on the map.</li>}
      </ul>}
    </div>
    <button className={`pick-button ${picking ? 'active' : ''}`} type="button" aria-label={`Pick ${label.toLowerCase()} on map`} aria-pressed={picking} onClick={onPick}>
      <svg width="19" height="19" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="6" stroke="currentColor" strokeWidth="1.5"/><circle cx="12" cy="12" r="2" fill="currentColor"/><path d="M12 2v4m0 12v4M2 12h4m12 0h4" stroke="currentColor" strokeWidth="1.5"/></svg>
    </button>
  </div>;
}

// The existing API has no lightweight validity endpoint. A preview is also
// the authoritative preflight for the selected instant, including bucket rounding.
function useShadowProbe(queue, slot, timestamp, delay = 300) {
  const [response, setResponse] = useState(null);
  useEffect(() => {
    if (!timestamp) return;
    const timer = setTimeout(() => queue.submit(slot, () => api(shadowPath(timestamp)),
      result => setResponse({timestamp, result}),
      error => setResponse({timestamp, error})), delay);
    return () => {clearTimeout(timer); queue.invalidate(slot);};
  }, [queue, slot, timestamp, delay]);
  return response?.timestamp === timestamp ? response : null;
}

function tryTime(date, time) {
  try { return dubaiISO(date, time); } catch { return null; }
}

function recoveryCandidates(timestamp) {
  const {date, time} = dubaiFields(timestamp);
  // These are fallback choices, not calculated daylight boundaries. Show one
  // only after the backend confirms it is supported on this date.
  const options = ['00:00', '12:00', '22:00'].filter(option => option !== time);
  return options.map(option => dubaiISO(date, option))
    .sort((a, b) => Math.abs(Date.parse(a) - Date.parse(timestamp)) - Math.abs(Date.parse(b) - Date.parse(timestamp)));
}

export default function App() {
  const [{coverage, context, buildings}, setData] = useState({});
  const [bootError, setBootError] = useState('');
  const [origin, setOrigin] = useState(null), [destination, setDestination] = useState(null);
  const [timing, setTiming] = useState(dubaiFields), [mode, setMode] = useState('now'), [liveNow, setLiveNow] = useState(dubaiFields);
  const [deadline, setDeadline] = useState(''), [wait, setWait] = useState(10), [detour, setDetour] = useState(2), [network, setNetwork] = useState('screening');
  const [arrivalPreview, setArrivalPreview] = useState(null);
  const [picking, setPicking] = useState(null), [pickError, setPickError] = useState('');
  const [locating, setLocating] = useState(false), [locationMessage, setLocationMessage] = useState('');
  const [detected, setDetected] = useState(null);
  const [intent, setIntent] = useState(null), [journeyResponse, setJourneyResponse] = useState(null);
  const [compared, setCompared] = useState(null), [highlight, setHighlight] = useState(null);
  const [recovery, setRecovery] = useState(null), [checkingRecovery, setCheckingRecovery] = useState(false);
  const [focus, setFocus] = useState(null), [fitToken, setFitToken] = useState(0);
  const [about, setAbout] = useState(false), [plannerCollapsed, setPlannerCollapsed] = useState(false);
  const [dialOpen, setDialOpen] = useState(false);
  const [queue] = useState(() => new LatestQueue());
  const dialog = useRef(null), locationRequest = useRef(0);

  const places = useMemo(() => districtPlaces(buildings, context?.places, coverage?.boundary.geometry), [buildings, context, coverage]);
  const minimumSun = coverage?.limits.min_solar_elevation_deg ?? 25;
  const current = mode === 'now' ? liveNow : timing;
  const date = current.date;
  const scheduledStart = tryTime(date, current.time);
  const departure = intent?.body.departure || intent?.body.earliest_departure;
  const previewISO = coverage && (mode === 'now' ? departure || scheduledStart
    : tryTime(date, mode === 'arrive' && arrivalPreview ? arrivalPreview : timing.time));
  const preview = useShadowProbe(queue, 'shadow', previewISO);
  // A shadow preview in Arrive by can differ from its earliest departure.
  // Leave now also checks the exact submitted instant rather than a rounded one.
  const startISO = mode === 'now' ? scheduledStart : tryTime(date, timing.time);
  const startProbe = useShadowProbe(queue, 'start', coverage && startISO !== previewISO ? startISO : null);
  const startStatus = startISO === previewISO ? preview : startProbe;
  const departureStatus = departure === previewISO ? preview : startStatus;
  const checkedDeparture = Boolean(intent?.departureValidated || (departure === departureStatus?.timestamp && departureStatus?.result));
  const journey = journeyResponse?.intent === intent ? journeyResponse : null;
  const view = journey?.view;
  const journeyLoading = Boolean(intent && !journey && !departureStatus?.error);
  const journeyError = journey?.error || (intent && departureStatus?.error);
  const comparison = compared?.view === view ? compared : null;
  const stretchKey = highlight?.view === view ? highlight?.key : null;
  const stretches = useMemo(() => ({
    shortest: longestSunnyStretch(view?.baseline, coverage?.metadata.metric_crs),
    alternative: longestSunnyStretch(view?.alternative, coverage?.metadata.metric_crs),
  }), [view, coverage]);
  const unsupportedPreview = isUnsupportedDaylight(preview?.error?.code);
  const unsupportedStart = isUnsupportedDaylight(startStatus?.error?.code);
  const unsupportedWalk = isUnsupportedDaylight(journeyError?.code);
  const invalidTime = unsupportedStart || unsupportedPreview || unsupportedWalk;
  const invalidDeadline = mode === 'arrive' && deadline && scheduledStart && deadline <= timing.time;
  const recoveryTimestamp = unsupportedStart ? startISO : unsupportedPreview ? previewISO : unsupportedWalk ? departure : null;
  const displayedShadows = comparison?.rows?.[comparison.mapIndex]?.shadows || preview?.result;
  const displayTime = comparison?.rows?.[comparison.mapIndex]?.departure || previewISO;
  const shadowStatus = displayedShadows?.state === 'night' ? 'Night · no direct sunlight'
    : displayedShadows ? `Shadows sampled at ${clock(displayedShadows.solar.timestamp)} UAE`
    : preview?.error ? (unsupportedPreview ? 'Unsupported daylight' : 'Shadows unavailable')
    : previewISO ? 'Checking time…' : 'Choose a preview date and time';
  const exampleAvailable = places.some(p => p.id === example.origin) && places.some(p => p.id === example.destination);

  useEffect(() => {
    let active = true;
    (async () => {
      const coverage = await api('/api/coverage');
      const context = await api('/api/map-context');
      const buildings = await api('/api/buildings');
      if (active) setData({coverage, context, buildings});
    })().catch(error => {if (active) setBootError(error.message);});
    return () => {active = false; locationRequest.current++;};
  }, []);
  useEffect(() => {
    if (mode !== 'now') return;
    const update = () => {
      const next = dubaiFields();
      setLiveNow(old => old.date === next.date && old.time === next.time ? old : next);
    };
    update();
    const interval = setInterval(update, 1000);
    return () => clearInterval(interval);
  }, [mode]);
  useEffect(() => {
    if (!intent || !checkedDeparture) return;
    const {path, body, optimisation} = intent;
    queue.submit('journey', () => api(path, body),
      result => setJourneyResponse({intent, view: routeView(result, optimisation)}),
      error => setJourneyResponse({intent, error}));
    return () => queue.invalidate('journey');
  }, [intent, checkedDeparture, queue]);
  useEffect(() => () => queue.invalidate('later'), [view, queue]);
  useEffect(() => {if (about) dialog.current?.showModal(); else dialog.current?.close();}, [about]);

  function clearJourney() {
    setIntent(null); setJourneyResponse(null); setCompared(null); setHighlight(null);
  }
  function clearRecovery() {
    queue.invalidate('recovery'); setRecovery(null); setCheckingRecovery(false);
  }
  function invalidateLocation() {
    locationRequest.current++;
    setLocating(false); setLocationMessage(''); setDetected(null);
  }
  function selectPlace(endpoint, place) {
    clearJourney();
    if (endpoint === 'origin') {invalidateLocation(); setOrigin(place);}
    else setDestination(place);
    if (place) setFocus({coordinate: place.coordinate});
    setPicking(null); setPickError('');
  }
  function chooseOnMap(endpoint) {
    if (endpoint === 'origin') invalidateLocation();
    setPicking(picking === endpoint ? null : endpoint); setPickError('');
    if (matchMedia('(max-width: 720px)').matches) setPlannerCollapsed(true);
  }
  function locateOrigin() {
    if (!navigator.geolocation) {
      setLocationMessage('Location is unavailable in this browser. Search or pick a point on the map.');
      return;
    }
    const request = ++locationRequest.current;
    setPicking(null); setPickError(''); setLocating(true); setLocationMessage(''); setDetected(null);
    const accuracyLimit = coverage.limits.max_snap_m;
    const locationFailed = message => setLocationMessage(`${message} Search or pick a point on the map.`);
    navigator.geolocation.getCurrentPosition(({coords: {longitude, latitude, accuracy}}) => {
      if (request !== locationRequest.current) return;
      setLocating(false);
      const coordinate = [longitude, latitude], boundary = coverage.boundary.geometry;
      if (![longitude, latitude, accuracy].every(Number.isFinite)) locationFailed('Location is unavailable.');
      else if (accuracy > accuracyLimit) locationFailed(`Location is too imprecise (±${Math.ceil(accuracy)} m; ${accuracyLimit} m or better needed).`);
      else if (!withinBoundary(coordinate, boundary)) locationFailed('Your location is outside the mapped Business Bay district.');
      else {
        const onWater = context.water.features.some(feature => withinBoundary(coordinate, feature.geometry));
        const nearPath = hasNearbyScreeningPath(coordinate, context.roads, coverage.metadata.metric_crs, accuracyLimit);
        if (onWater || nearPath === false) {
          setDetected(coordinate); setFocus({coordinate});
          locationFailed(onWater ? 'Your detected location is on mapped water.' : `Your detected location has no mapped walking path within ${accuracyLimit} m.`);
        } else {
          selectPlace('origin', {name: 'Current location', coordinate});
          setLocationMessage(`Detected location (±${Math.ceil(accuracy)} m). The route calculation checks walking access.`);
        }
      }
    }, error => {
      if (request !== locationRequest.current) return;
      setLocating(false);
      locationFailed(error.code === 1 ? 'Location permission was denied.' : error.code === 3 ? 'Finding your location timed out.' : 'Your location is unavailable.');
    }, {enableHighAccuracy: true, maximumAge: 0, timeout: 10000});
  }
  function pick(coordinate) {
    if (!coverage || !picking) return;
    if (!withinBoundary(coordinate, coverage.boundary.geometry)) {setPickError('Choose a point inside the dashed Business Bay boundary.'); return;}
    selectPlace(picking, {name: picking === 'origin' ? 'Selected start' : 'Selected destination', coordinate});
  }
  function updateTiming(next) {
    clearJourney(); clearRecovery(); setTiming(next); setArrivalPreview(null);
  }
  function switchMode(next) {
    if (next === mode) return;
    updateTiming(mode === 'now' ? dubaiFields() : timing);
    setMode(next);
  }
  function previewTime(minutesOfDay) {
    const time = `${String(Math.floor(minutesOfDay / 60)).padStart(2, '0')}:${String(minutesOfDay % 60).padStart(2, '0')}`;
    if (mode === 'arrive') {
      clearRecovery(); setCompared(null); setArrivalPreview(time);
    } else {
      updateTiming({date, time}); setMode('depart');
    }
  }
  function getRecovery() {
    if (!recoveryTimestamp) return;
    setCheckingRecovery(true);
    queue.submit('recovery', async () => {
      for (const timestamp of recoveryCandidates(recoveryTimestamp)) {
        try {await api(shadowPath(timestamp)); return timestamp;}
        catch (error) {if (!isUnsupportedDaylight(error.code)) throw error;}
      }
      return null;
    }, timestamp => {setRecovery({for: recoveryTimestamp, timestamp}); setCheckingRecovery(false);},
    error => {setRecovery({for: recoveryTimestamp, error: error.message}); setCheckingRecovery(false);});
  }
  function acceptRecovery(timestamp) {
    const next = dubaiFields(timestamp);
    if (mode === 'arrive' && !unsupportedStart && !unsupportedWalk) {
      clearRecovery(); setCompared(null); setArrivalPreview(next.time);
    } else {
      updateTiming(next);
      if (mode !== 'arrive') setMode('depart');
    }
  }
  function submitWalk(e) {
    e.preventDefault();
    if (!origin || !destination || !startStatus?.result) return;
    setCompared(null);
    try {
      const options = {origin: origin.coordinate, destination: destination.coordinate, date, time: current.time,
        instant: mode === 'now' ? new Date() : null, deadline: mode === 'arrive' ? deadline : '', wait, network, detour};
      setIntent({...journeyQuery(options), departureValidated: mode !== 'now'});
    } catch (error) {
      setIntent(null); setJourneyResponse({intent: null, error});
    }
  }
  function startExample() {
    const a = places.find(p => p.id === example.origin), b = places.find(p => p.id === example.destination);
    invalidateLocation(); clearRecovery(); setPicking(null); setPickError('');
    setOrigin(a); setDestination(b); setTiming({date: example.date, time: example.time}); setMode('depart'); setArrivalPreview(null);
    setDetour(2); setNetwork('screening'); setCompared(null);
    setIntent(journeyQuery({origin: a.coordinate, destination: b.coordinate, date: example.date, time: example.time, detour: 2, network: 'screening'}));
  }
  function compareLater() {
    const first = view.baseline, original = view.routeDeparture;
    const later = instantInDubai(Date.parse(original) + 10 * 60 * 1000);
    setCompared({view, loading: true});
    queue.submit('later', async () => {
      const body = {origin: intent.body.origin, destination: intent.body.destination, mode: intent.body.mode, max_detour_seconds: 0, departure: later};
      const result = await api('/api/routes/compare', body);
      if (!sameShortestPath(first, result.baseline) || (view.raw.dataset_id && view.raw.dataset_id !== result.dataset_id)
        || assumedSunTime(first) === null || assumedSunTime(result.baseline) === null) {
        throw new Error('The API could not confirm a matching shortest path with exposure at both times.');
      }
      const shadows = async timestamp => {
        if (timestamp === previewISO && preview?.result) return preview.result;
        try {return await api(shadowPath(timestamp));} catch {return null;}
      };
      return [
        {departure: original, route: first, shadows: await shadows(original)},
        {departure: later, route: result.baseline, shadows: await shadows(later)},
      ];
    }, rows => setCompared({view, rows, mapIndex: rows[0].shadows ? 0 : null}),
    error => setCompared({view, error: `${arrivalText(later, date)} UAE is unavailable for this comparison. ${error.message} The original walk is still shown.`}));
  }
  function toggleStretch(key) {
    setHighlight(stretchKey === key ? null : {view, key});
    if (stretchKey !== key && matchMedia('(max-width: 720px)').matches) document.querySelector('.map-panel')?.scrollIntoView({block: 'start'});
  }

  const time = displayTime ? clock(displayTime) : current.time;
  const dialTime = previewISO ? clock(previewISO) : current.time;
  const sliderMinute = dialTime ? Number(dialTime.slice(0, 2)) * 60 + Number(dialTime.slice(3)) : 0;
  const selectionOutside = [origin, destination].some(place => place?.inCoverage === false);
  const availabilityMessage = (unsupportedPreview || unsupportedStart) && `Daylight needs solar elevation of at least ${minimumSun}° at both the selected and sampled times. Nighttime is supported.`;
  const recoveryResult = recovery?.for === recoveryTimestamp ? recovery : null;
  const recoveryControls = invalidTime && <div className="solar-recovery">
    {recoveryResult?.timestamp ? <button className="small-action" type="button" onClick={() => acceptRecovery(recoveryResult.timestamp)}>Use {clock(recoveryResult.timestamp)} UAE</button>
      : <button className="small-action" type="button" disabled={checkingRecovery} onClick={getRecovery}>{checkingRecovery ? 'Checking…' : 'Find a supported preview time'}</button>}
    {recoveryResult?.timestamp && <small>Preview checked; walking samples are checked during routing.</small>}
    {recoveryResult && !recoveryResult.timestamp && <small>{recoveryResult.error || 'No fallback preview was found on this date.'}</small>}
  </div>;

  return <div className="app-shell">
    <header className="app-header"><a className="brand" href="/" aria-label="ShadeShift home"><Sun/><span>shadeshift<span className="brand-dot">.</span></span></a>
      <div className="header-location"><span className="location-icon">◉</span> Business Bay <span className="muted">/ Dubai</span></div>
      <button type="button" className="about-button" onClick={() => setAbout(true)}>How it works <span aria-hidden="true">＋</span></button></header>
    <main className={`workspace${plannerCollapsed ? ' planner-collapsed' : ''}`}>
      <aside className="journey-panel" aria-label="Journey planner">
        <button type="button" className="planner-toggle" aria-expanded={!plannerCollapsed} aria-controls="planner-content" onClick={() => setPlannerCollapsed(open => !open)}>{plannerCollapsed ? 'Open walk planner' : 'Collapse planner'}</button>
        <div id="planner-content">
          <div className="panel-intro"><span className="eyebrow">A DIFFERENT WAY THROUGH THE CITY</span><h1>Follow the shade.</h1><p>Compare a little extra walking<br/>with a different sunlight journey.</p></div>
          <form onSubmit={submitWalk}>
            <div className="places">
              <PlaceInput letter="A" label="From" value={origin} onChange={place => selectPlace('origin', place)} places={places}
                access={view?.raw.origin_access_point} picking={picking === 'origin'} onPick={() => chooseOnMap('origin')}/>
              <div className="swap-row"><span/><button type="button" onClick={() => {selectPlace('origin', destination); setDestination(origin);}} aria-label="Swap origin and destination">⇅</button></div>
              <PlaceInput letter="B" label="To" value={destination} onChange={place => selectPlace('destination', place)} places={places}
                access={view?.raw.destination_access_point} picking={picking === 'destination'} onPick={() => chooseOnMap('destination')}/>
            </div>
            <div className="start-actions">
              <button type="button" className="small-action location-button" disabled={!coverage || locating} onClick={locateOrigin}>{locating ? 'Finding your location…' : 'Use my current location'}</button>
              <button type="button" className="small-action" disabled={!exampleAvailable} onClick={startExample}>Try an example walk</button>
            </div>
            <p className="field-note location-message" role="status">{locationMessage}</p>
            {selectionOutside && <p className="field-note" role="status">That building’s mapped point is outside the walking boundary. Pick an access point inside Business Bay.</p>}
            <p className="field-note">Search the whole district or use the target to pick on the map.</p>
            <label className="timing-menu">Walk timing<select value={mode} onChange={e => switchMode(e.target.value)}>
              <option value="now">Leave now</option><option value="depart">Depart at</option><option value="arrive">Arrive by</option>
            </select></label>
            {mode !== 'now' && <div className="time-fields">
              <label>Date<input aria-label="Journey date" type="date" required value={timing.date} onInput={e => updateTiming({...timing, date: e.target.value})} onChange={e => updateTiming({...timing, date: e.target.value})}/></label>
              <label>{mode === 'arrive' ? 'Earliest departure' : 'Departure'}<input aria-label={mode === 'arrive' ? 'Earliest departure' : 'Departure time'} type="time" required value={timing.time}
                onInput={e => updateTiming({...timing, time: e.target.value})} onChange={e => updateTiming({...timing, time: e.target.value})}/></label>
            </div>}
            {mode === 'arrive' && <>
              <div className="time-fields">
                <label>Arrive-by deadline<input aria-label="Arrival deadline" type="time" required value={deadline} onInput={e => {setDeadline(e.target.value); clearJourney();}} onChange={e => {setDeadline(e.target.value); clearJourney();}}/></label>
                <label>Max waiting<select aria-label="Maximum waiting" value={wait} onChange={e => {setWait(Number(e.target.value)); clearJourney();}}>{[0, 5, 10, 15, 20, 30, 60].map(n => <option key={n} value={n}>{n} min</option>)}</select></label>
              </div>
              <p className="field-note">Search from the earliest departure to find a walk that meets the same-day deadline. The Sun Dial previews shadows independently.</p>
              {invalidDeadline && <p className="field-note" role="status">The deadline must be after the earliest departure on the selected date.</p>}
            </>}
            {availabilityMessage && <p className="field-note" role="status">{availabilityMessage}</p>}
            {recoveryControls}
            {startStatus?.error && !unsupportedStart && <p className="field-note" role="status">Could not check the departure: {startStatus.error.message} Try another time.</p>}
            <div className="detour-label"><label htmlFor="detour">Extra walking, at most</label><strong>{detour} min</strong></div>
            <input id="detour" className="detour-slider" type="range" min="0" max="10" step="1" value={detour} onChange={e => {setDetour(Number(e.target.value)); clearJourney();}}/>
            <details className="routing-options"><summary>Routing options</summary><label>Mapped network<select value={network} onChange={e => {setNetwork(e.target.value); clearJourney();}}><option value="screening">All eligible mapped paths</option><option value="mapped_paths">Separate pedestrian paths only</option></select></label><p>Separate paths are incompletely mapped. All paths may include road centre lines.</p></details>
            <button type="submit" className="find-button" disabled={!origin || !destination || selectionOutside || !startStatus?.result || journeyLoading || (mode !== 'now' && unsupportedWalk) || (mode === 'arrive' && !deadline) || Boolean(invalidDeadline)}>
              {journeyLoading ? <><span className="spinner"/> Checking your journey…</> : <><Sun small/> Find my route</>}
            </button>
            <p className="timezone-note">All times UAE · UTC+4</p>
          </form>
          {bootError && <div className="error-card" role="alert"><strong>Couldn’t load the district</strong><p>{bootError}</p><button onClick={() => location.reload()}>Try again</button></div>}
          {journeyError && <div className="error-card" role="alert"><strong>{unsupportedWalk ? 'Sunlight unavailable during this walk' : 'This journey isn’t available'}</strong>
            <p>{journeyError.message}{unsupportedWalk && ' Choose a different departure and try the walk again.'}</p>
            {['no_nearby_path', 'out_of_coverage', 'endpoint_on_water', 'no_path', 'same_access_point'].includes(journeyError.code) &&
              <p>Try another mapped place or pick a point nearer to an eligible walking path. The destination is kept when you change the origin.</p>}
          </div>}
          <JourneyResults view={view} date={date} minimumSun={minimumSun} stretches={stretches} stretchKey={stretchKey}
            onToggleStretch={toggleStretch}
            comparison={comparison} onCompare={compareLater} onToggleShadows={mapIndex => setCompared({...comparison, mapIndex})}
            onInspectDeparture={iso => {updateTiming(dubaiFields(iso)); setMode('depart');}}/>
          <footer className="panel-footer">Sunlight planning prototype.<br/>Heights, sidewalk positions and access are unverified.</footer>
        </div>
      </aside>
      <section className={`map-panel${dialOpen ? ' dial-open' : ''}`} aria-label="Living map">
        <CityMap coverage={coverage} context={context} buildings={buildings} labels={places} shadows={displayedShadows}
          origin={origin} destination={destination} detected={detected} picking={picking} onPick={pick} view={view} focus={focus} stretch={stretches[stretchKey]?.geometry} fitToken={fitToken}/>
        <div className="map-heading"><span className="eyebrow">YOUR LIVING MAP</span><h2>Business Bay<span>Dubai, United Arab Emirates</span></h2><span className="map-coverage">{coverage ? `${coverage.metadata.summary.boundary_area_km2.toFixed(2)} km² mapped district` : 'Loading district…'}</span></div>
        <div className="map-actions"><button type="button" title="Fit district" aria-label="Fit Business Bay district" onClick={() => setFitToken(n => n + 1)}>⌗</button><span className="north" title="North up">N<span>◇</span></span></div>
        {picking && <div className="pick-notice" role="status">Click to set your {picking === 'origin' ? 'start' : 'destination'}.<button onClick={() => setPicking(null)}>Cancel</button></div>}
        {pickError && <div className="map-error" role="alert">{pickError}</div>}
        {preview?.error && !comparison?.rows && <div className="map-error shadow-error" role="status">{unsupportedPreview ? availabilityMessage : preview.error.message}</div>}
        <div className="map-legend"><span><i className="shade"/>Modelled shade</span><span><i className="route-dash"/>Shortest</span><span><i className="route-line"/>Alternative</span>{view && <span><i className="walking-access-key"/>Walking access</span>}<span><i className="sun"/>{sunAssumption}</span></div>
        <div className="sun-dial">
          <button type="button" className="dial-top dial-button" aria-expanded={dialOpen} aria-controls="dial-slider" onClick={() => setDialOpen(open => !open)}>
            <span className="dial-label"><Sun small/> THE SUN DIAL</span><span className="shadow-status" aria-live="polite">{shadowStatus}</span><strong>{time}<small>UAE {dialOpen ? '⌃' : '⌄'}</small></strong>
          </button>
          <div id="dial-slider" hidden={!dialOpen}>
            <input type="range" aria-label="Sun dial time" aria-valuetext={`${dialTime} UAE${unsupportedPreview ? ', unsupported' : ''}`} min="0" max="1439" step="1" value={sliderMinute} onChange={e => previewTime(Number(e.target.value))}/>
            <div className="dial-ticks"><span>00:00</span><span>06:00</span><span>12:00</span><span>18:00</span><span>23:59</span></div>
          </div>
        </div>
        <div className="map-credit">Local vector map · OSM + GBA · No live map tiles</div>
      </section>
    </main>
    <dialog ref={dialog} className="about-dialog" onClose={() => setAbout(false)}><button className="close-dialog" onClick={() => setAbout(false)} aria-label="Close explanation">×</button><span className="eyebrow">SHADE, WITH CONTEXT</span><h2>A model of a moving city.</h2><p>ShadeShift uses mapped buildings, a pedestrian graph and the sun’s position to compare walks in Business Bay.</p><p>Amber shows assumed sunlight where building heights are unknown. Known modelled shade takes precedence. Unmodelled paths remain unknown. Daylight requires solar elevation of at least {minimumSun}°; night is supported separately.</p><p>Routes begin and end at walking access points. Connections to actual entrances are unverified and not included.</p><p className="source-note">© OpenStreetMap contributors · ODbL. GlobalBuildingAtlas, Zhu et al. 2025 · CC BY-NC 4.0 estimated heights. Local prototype.</p><a href="/docs" target="_blank" rel="noreferrer">Explore the data API</a></dialog>
  </div>;
}
