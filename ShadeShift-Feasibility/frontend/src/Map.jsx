import React, {useEffect, useRef} from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

const swap = ([lon, lat]) => [lat, lon];
function popup(properties) {
  const node = document.createElement('div');
  const title = document.createElement('strong');
  title.textContent = properties.name_en || properties.name || 'Building'; node.append(title);
  const text = document.createElement('p');
  text.textContent = `${properties.height_m == null ? 'Height unknown' : `${Number(properties.height_m).toFixed(1)} m`} · ${String(properties.height_source).replaceAll('_', ' ')}. ${properties.height_is_estimated ? 'Estimated height. ' : ''}Not field verified.`;
  node.append(text); return node;
}

export default function CityMap({coverage, context, buildings, shadows, origin, destination, picking, onPick, view, showUnknown, fitToken}) {
  const host = useRef(null), map = useRef(null), layers = useRef({}), pickRef = useRef(onPick), pickingRef = useRef(picking);
  pickRef.current = onPick; pickingRef.current = picking;
  useEffect(() => {
    const m = L.map(host.current, {zoomControl: false, preferCanvas: true, minZoom: 12, maxZoom: 20,
      zoomAnimation: !matchMedia('(prefers-reduced-motion: reduce)').matches}).setView([25.188, 55.272], 15);
    map.current = m;
    [['water', 210], ['roads', 220], ['unknown', 230], ['shade', 240], ['buildings', 250], ['boundary', 260], ['routes', 410]].forEach(([name, z]) => { m.createPane(name).style.zIndex = z; });
    L.control.zoom({position: 'topright'}).addTo(m); L.control.scale({position: 'bottomright', imperial: false}).addTo(m);
    m.attributionControl.setPrefix(false);
    m.attributionControl.addAttribution('© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">OpenStreetMap contributors</a> · GBA Zhu et al. 2025');
    m.on('click', e => { if (pickingRef.current) pickRef.current([e.latlng.lng, e.latlng.lat]); });
    const observer = new ResizeObserver(() => m.invalidateSize()); observer.observe(host.current);
    return () => {observer.disconnect(); m.remove(); map.current = null;};
  }, []);
  const replace = (name, layer) => {
    if (!map.current) return;
    layers.current[name]?.remove(); layers.current[name] = layer; layer?.addTo(map.current);
  };
  useEffect(() => {
    if (!coverage || !map.current) return;
    const b = L.geoJSON(coverage.boundary, {pane: 'boundary', interactive: false, style: {color: '#68756C', weight: 1.4, dashArray: '5 7', fill: false}});
    replace('boundary', b); map.current.fitBounds(b.getBounds(), {padding: [35, 35], animate: false});
    map.current.setMaxBounds(b.getBounds().pad(.6));
  }, [coverage, fitToken]);
  useEffect(() => {
    if (!context) return;
    replace('water', L.geoJSON(context.water, {pane: 'water', interactive: false, style: {color: '#B6CECD', fillColor: '#C4DAD8', fillOpacity: 1, weight: .5}}));
    replace('roads', L.geoJSON(context.roads, {pane: 'roads', interactive: false, style: {color: '#D5D6CA', weight: 2.2, opacity: .9}}));
  }, [context]);
  useEffect(() => {
    if (!buildings) return;
    replace('buildings', L.geoJSON(buildings, {pane: 'buildings', style: f => ({color: '#F5F4EC', weight: .6,
      fillColor: f.properties.height_m == null ? '#B6BAB4' : '#CDCFC2', fillOpacity: .94}), onEachFeature: (f, layer) => {
        layer.bindPopup(popup(f.properties));
        layer.on('click', e => { if (pickingRef.current) { layer.closePopup(); pickRef.current([e.latlng.lng, e.latlng.lat]); } });
      }}));
  }, [buildings]);
  useEffect(() => {
    const features = shadows?.features || [];
    replace('shade', L.geoJSON({type: 'FeatureCollection', features: features.filter(f => f.properties.role === 'modelled_shade')}, {
      pane: 'shade', interactive: false, style: {color: '#426B55', fillColor: '#426B55', fillOpacity: .31, weight: .3}}));
    replace('unknown', showUnknown ? L.geoJSON({type: 'FeatureCollection', features: features.filter(f => f.properties.role === 'unknown_building_influence')}, {
      pane: 'unknown', interactive: false, style: {color: '#68756C', fillColor: '#68756C', fillOpacity: .10, weight: .7, dashArray: '4 5'}}) : null);
  }, [shadows, showUnknown]);
  useEffect(() => {
    for (const [key, point, letter] of [['origin', origin, 'A'], ['destination', destination, 'B']]) {
      replace(key, point ? L.marker(swap(point.coordinate), {icon: L.divIcon({className: `endpoint endpoint-${letter}`, html: `<span>${letter}</span>`, iconSize: [30, 30], iconAnchor: [15, 15]}),
        keyboard: true, title: `${letter}: ${point.name}`}).bindTooltip(point.name, {direction: 'top'}) : null);
    }
  }, [origin, destination]);
  useEffect(() => {
    const group = L.featureGroup();
    const addRoute = (route, style) => { if (route?.geometry) L.geoJSON(route.geometry, {pane: 'routes', interactive: false, style}).addTo(group); };
    addRoute(view?.baseline, {color: '#D29B48', weight: 6, dashArray: '9 8', opacity: 1});
    addRoute(view?.alternative, {color: '#253D30', weight: 4, opacity: 1});
    replace('routes', group);
    if (group.getLayers().length) map.current.fitBounds(group.getBounds(), {padding: [70, 70], maxZoom: 17, animate: false});
  }, [view]);
  return <div ref={host} className={`city-map ${picking ? 'is-picking' : ''}`} aria-label="Business Bay map. Choose places in the journey panel or pick points on the map." />;
}
