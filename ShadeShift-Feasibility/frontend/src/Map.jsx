import React, {useEffect, useLayoutEffect, useRef} from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import {buildingName} from './model.js';

const swap = ([lon, lat]) => [lat, lon];
function popup(properties) {
  const node = document.createElement('div');
  const title = document.createElement('strong');
  title.textContent = buildingName(properties); node.append(title);
  const text = document.createElement('p');
  const height = properties.height_m == null ? 'Height unknown' : `${Number(properties.height_m).toFixed(1)} m`;
  const source = properties.height_source?.replaceAll('_', ' ');
  const floors = properties.floor_count == null ? '' : ` · ${properties.floor_count} mapped floors`;
  text.textContent = `${height}${source ? ` · ${source}` : ''}${floors}. ${properties.height_is_estimated ? 'Estimated height. ' : ''}Not field verified.`;
  node.append(text); return node;
}

export default function CityMap({coverage, context, buildings, labels, shadows, origin, destination, detected, picking, onPick, view, focus, stretch, fitToken}) {
  const host = useRef(null), map = useRef(null), layers = useRef({}), pickRef = useRef(onPick), pickingRef = useRef(picking);
  pickRef.current = onPick; pickingRef.current = picking;
  useEffect(() => {
    const m = L.map(host.current, {zoomControl: false, preferCanvas: true, minZoom: 12, maxZoom: 20,
      zoomAnimation: !matchMedia('(prefers-reduced-motion: reduce)').matches}).setView([25.188, 55.272], 15);
    map.current = m;
    [['water', 210], ['unknown', 220], ['shade', 230], ['roads', 240], ['buildings', 250], ['boundary', 260], ['building-labels', 380], ['routes', 410], ['stretch', 415], ['access', 590]].forEach(([name, z]) => { m.createPane(name).style.zIndex = z; });
    m.getPane('building-labels').style.pointerEvents = 'none';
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
        layer.on('click', e => {
          if (!pickingRef.current) return;
          layer.closePopup();
          L.DomEvent.stopPropagation(e);
          pickRef.current([e.latlng.lng, e.latlng.lat]);
        });
      }}));
  }, [buildings]);
  useLayoutEffect(() => {
    if (!shadows?.features.length) {
      replace('shade', null); replace('unknown', null);
      return;
    }
    const {features} = shadows;
    replace('shade', L.geoJSON({type: 'FeatureCollection', features: features.filter(f => f.properties.role === 'modelled_shade')}, {
      pane: 'shade', interactive: false, style: {color: '#426B55', fillColor: '#B8C7AF', fillOpacity: 1, weight: .3}}));
    replace('unknown', L.geoJSON({type: 'FeatureCollection', features: features.filter(f => f.properties.role === 'unknown_building_influence')}, {
      pane: 'unknown', interactive: false, style: {color: '#CC9341', fillColor: '#E5B66A', fillOpacity: .46, weight: .7, dashArray: '4 5'}}));
  }, [shadows]);
  useEffect(() => {
    for (const [key, point, letter] of [['origin', origin, 'A'], ['destination', destination, 'B']]) {
      const tooltip = document.createElement('span');
      tooltip.textContent = point?.name || '';
      replace(key, point ? L.marker(swap(point.coordinate), {icon: L.divIcon({className: `endpoint endpoint-${letter}`, html: `<span>${letter}</span>`, iconSize: [30, 30], iconAnchor: [15, 15]}),
        keyboard: true, title: `${letter}: ${point.name}`}).bindTooltip(tooltip, {direction: 'top'}) : null);
    }
  }, [origin, destination]);
  useEffect(() => {
    replace('detected', detected ? L.circleMarker(swap(detected), {pane: 'access', radius: 7, color: '#426B55',
      fillColor: '#fff', fillOpacity: 1, weight: 2, dashArray: '3 3'}).bindTooltip('Detected location · not used for routing') : null);
  }, [detected]);
  useEffect(() => {
    if (focus && map.current) map.current.setView(swap(focus.coordinate), Math.max(map.current.getZoom(), 17), {animate: false});
  }, [focus]);
  useLayoutEffect(() => {
    const group = L.featureGroup();
    const addRoute = (route, style) => { if (route?.geometry) L.geoJSON(route.geometry, {pane: 'routes', interactive: false, style}).addTo(group); };
    addRoute(view?.baseline, {color: '#D29B48', weight: 6, dashArray: '9 8', opacity: 1});
    addRoute(view?.alternative, {color: '#253D30', weight: 4, opacity: 1});
    replace('routes', group);
    if (group.getLayers().length) map.current.fitBounds(group.getBounds(), {padding: [70, 70], maxZoom: 17, animate: false});
  }, [view]);
  useLayoutEffect(() => {
    replace('stretch', stretch ? L.geoJSON(stretch, {pane: 'stretch', interactive: false,
      style: {color: '#F4BB47', weight: 9, opacity: 1}}) : null);
  }, [stretch]);
  useEffect(() => {
    const group = L.layerGroup();
    const line = view?.baseline?.geometry?.coordinates;
    for (const [key, selected, pathPoint, letter] of [['origin', origin, line?.[0], 'A'], ['destination', destination, line?.at(-1), 'B']]) {
      const access = view?.raw[`${key}_access_point`]?.coordinate || pathPoint;
      if (!access || !selected || map.current.distance(swap(access), swap(selected.coordinate)) < 1) continue;
      L.circleMarker(swap(access), {pane: 'access', radius: 5, color: '#253D30', fillColor: '#fff', fillOpacity: 1, weight: 2})
        .bindTooltip(`${letter} · Walking access point`).addTo(group);
    }
    replace('access', group);
  }, [view, origin, destination]);
  useEffect(() => {
    const m = map.current;
    const group = L.layerGroup().addTo(m);
    const ranked = labels.filter(place => place.isBuilding).sort((a, b) => b.prominence - a.prominence);
    const paths = [view?.baseline, view?.alternative].filter(route => route?.geometry).map(route => route.geometry.coordinates);
    function renderLabels() {
      group.clearLayers();
      const zoom = m.getZoom();
      const limit = zoom <= 15 ? 7 : zoom <= 16 ? 17 : zoom === 17 ? 35 : 80;
      const size = m.getSize();
      const occupied = [origin, destination].filter(Boolean).map(place => {
        const pixel = m.latLngToContainerPoint(swap(place.coordinate));
        return L.bounds(pixel.subtract([24, 24]), pixel.add([24, 24]));
      });
      const pixelPaths = paths.map(path => path.map(coordinate => m.latLngToContainerPoint(swap(coordinate))));
      let shown = 0;
      for (const place of ranked) {
        if (shown >= limit) break;
        const latLng = swap(place.coordinate);
        if (!m.getBounds().contains(latLng)) continue;
        const label = document.createElement('span');
        label.textContent = place.name;
        label.dir = 'auto';
        const marker = L.marker(latLng, {pane: 'building-labels', keyboard: false, interactive: false,
          icon: L.divIcon({className: 'building-label', html: label, iconSize: [0, 0], iconAnchor: [0, 0]})}).addTo(group);
        const {width, height} = label.getBoundingClientRect();
        const pixel = m.latLngToContainerPoint(latLng);
        const padding = L.point(width / 2 + 5, height / 2 + 4);
        const box = L.bounds(pixel.subtract(padding), pixel.add(padding));
        const visible = L.bounds([8, 8], size.subtract([8, 8])).contains(box);
        const coversWalk = pixelPaths.some(path => path.some((point, i) => i > 0 && L.LineUtil.clipSegment(path[i - 1], point, box)));
        if (!visible || coversWalk || occupied.some(other => other.intersects(box))) group.removeLayer(marker);
        else {occupied.push(box); shown++;}
      }
    }
    renderLabels();
    m.on('moveend zoomend resize', renderLabels);
    return () => {m.off('moveend zoomend resize', renderLabels); group.remove();};
  }, [labels, view, origin, destination]);
  return <div ref={host} className={`city-map ${picking ? 'is-picking' : ''}`} aria-label="Business Bay map. Choose places in the journey panel or pick points on the map." />;
}
