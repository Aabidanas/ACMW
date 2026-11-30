import React, {useEffect, useLayoutEffect, useRef} from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import {buildingName} from './model.js';
import walkerImage from './assets/walker.png';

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

export default function CityMap({coverage, context, buildings, labels, shadows, origin, destination, detected, picking, onPick, view, focus, stretch, fitToken, emphasizedRoute, walkerRef, night=false}) {
  const host = useRef(null), map = useRef(null), layers = useRef({}), pickRef = useRef(onPick), pickingRef = useRef(picking);
  const routeBounds = useRef(null);
  pickRef.current = onPick; pickingRef.current = picking;
  function fitRoutes() {
    const m = map.current;
    if (!m || !routeBounds.current) return;
    const rect = host.current.getBoundingClientRect(), size = m.getSize();
    const panel = host.current.parentElement;
    const heading = panel.querySelector('.map-heading')?.getBoundingClientRect();
    const bottomControls = [...panel.querySelectorAll('.map-legend,.sun-dial')].map(el => el.getBoundingClientRect()).filter(r => r.height);
    const top = Math.max(40, (heading?.bottom || rect.top) - rect.top + 15);
    const bottom = Math.min(size.y * .48, Math.max(50, ...bottomControls.map(r => rect.bottom - r.top + 15)));
    const workspace = panel.closest('.workspace');
    const plannerElement = workspace.querySelector('.journey-panel');
    const planner = plannerElement?.getBoundingClientRect();
    const results = workspace.querySelector('.map-tools-column')?.getBoundingClientRect();
    const floating = planner && getComputedStyle(panel).position === 'absolute';
    const left = floating ? Math.max(35,planner.right-rect.left+24) : 35;
    const right = floating && results ? Math.max(40,rect.right-results.left+24) : 40;
    m.fitBounds(routeBounds.current, {paddingTopLeft:[left,top], paddingBottomRight:[right,bottom], maxZoom:17, animate:false});
  }
  useLayoutEffect(() => {
    const m = L.map(host.current, {zoomControl: false, preferCanvas: true, minZoom: 12, maxZoom: 20,
      zoomAnimation: !matchMedia('(prefers-reduced-motion: reduce)').matches}).setView([25.188, 55.272], 15);
    map.current = m;
    [['water', 210], ['unknown', 220], ['shade', 230], ['roads', 240], ['buildings', 250], ['boundary', 260], ['building-labels', 380], ['routes', 410], ['stretch', 415], ['access', 590]].forEach(([name, z]) => { m.createPane(name).style.zIndex = z; });
    m.getPane('building-labels').style.pointerEvents = 'none';
    m.createPane('route-emphasis').style.zIndex = 418;
    m.getPane('route-emphasis').style.pointerEvents = 'none';
    layers.current.emphasisRenderer = L.svg({pane:'route-emphasis'});
    // Full-size noninteractive canvas layers must not intercept named-label clicks.
    for (const name of ['water','unknown','shade','roads','boundary','routes','stretch','access']) m.getPane(name).style.pointerEvents = 'none';
    layers.current.accessRenderer = L.svg({pane: 'access'});
    L.control.zoom({position: 'topright'}).addTo(m); L.control.scale({position: 'bottomright', imperial: false}).addTo(m);
    m.attributionControl.setPrefix(false);
    m.attributionControl.addAttribution('© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">OpenStreetMap contributors</a> · GBA Zhu et al. 2025');
    m.on('click', e => pickRef.current([e.latlng.lng, e.latlng.lat]));
    const observer = new ResizeObserver(() => {m.invalidateSize({pan:false}); fitRoutes();}); observer.observe(host.current);
    return () => {observer.disconnect(); m.remove(); map.current = null;};
  }, []);
  const replace = (name, layer) => {
    if (!map.current) return;
    layers.current[name]?.remove(); layers.current[name] = layer; layer?.addTo(map.current);
  };
  useEffect(() => {
    if (!map.current || !walkerRef) return;
    const m=map.current;
    let marker=null;
    const positionPrecisely=()=>{
      if(!marker?.getElement())return;
      // Leaflet rounds ordinary markers to whole pixels. Keep the moving
      // figure at its fractional projected position for continuous travel.
      const point=m.project(marker.getLatLng(),m.getZoom()).subtract(m.getPixelOrigin());
      L.DomUtil.setPosition(marker.getElement(),point);
    };
    walkerRef.current=frame=>{
      if(!frame){marker?.remove();marker=null;return;}
      if(!marker){
        const figure=document.createElement('span');figure.className='walk-figure';
        const img=document.createElement('img');img.src=walkerImage;img.alt='';img.draggable=false;figure.append(img);
        marker=L.marker(swap(frame.coordinate),{icon:L.divIcon({className:'walk-marker',html:figure,iconSize:[44,52],iconAnchor:[22,49]}),
          interactive:false,keyboard:false,zIndexOffset:1200}).addTo(map.current);
      }
      marker.setLatLng(swap(frame.coordinate));
      positionPrecisely();
      const element=marker.getElement();
      element?.classList.toggle('is-walking',Boolean(frame.moving));
      // Unknown exposure stays neutral rather than suggesting sun or shade.
      if(element)element.dataset.exposure=['sun','shade','night'].includes(frame.category)?frame.category:'unknown';
    };
    m.on('zoomend moveend resize',positionPrecisely);
    return()=>{m.off('zoomend moveend resize',positionPrecisely);walkerRef.current=null;marker?.remove();};
  },[walkerRef,view]);
  useEffect(() => {
    if (!coverage || !map.current) return;
    const b = L.geoJSON(coverage.boundary, {pane: 'boundary', interactive: false, style: {color: '#68756C', weight: 1.4, dashArray: '5 7', fill: false}});
    replace('boundary', b);
    if (routeBounds.current && !fitToken) fitRoutes();
    else map.current.fitBounds(b.getBounds(), {padding: [35, 35], animate: false});
    map.current.setMaxBounds(b.getBounds().pad(.6));
  }, [coverage, fitToken]);
  useEffect(() => {
    if (!context) return;
    replace('water', L.geoJSON(context.water, {pane: 'water', interactive: false, style: {color: '#b6c5b4', fillColor: '#cbd6c8', fillOpacity: 1, weight: .5}}));
    replace('roads', L.geoJSON(context.roads, {pane: 'roads', interactive: false, style: {color: '#d9cbb7', weight: 2.2, opacity: .9}}));
  }, [context]);
  useEffect(() => {
    if (!buildings) return;
    replace('buildings', L.geoJSON(buildings, {pane: 'buildings', bubblingMouseEvents: false, style: f => ({color: '#f9f3e7', weight: .6,
      fillColor: f.properties.height_m == null ? '#b8b7ae' : '#dfd0b9', fillOpacity: .94}), onEachFeature: (f, layer) => {
        layer.bindPopup(popup(f.properties));
        layer.on('click', e => {
          if (e.originalEvent) L.DomEvent.stopPropagation(e.originalEvent);
          const place = labels.find(p => p.id === `building:${f.properties.building_id}`);
          pickRef.current([e.latlng.lng, e.latlng.lat], place);
        });
      }}));
  }, [buildings, labels]);
  useLayoutEffect(() => {
    if (!shadows?.features.length) {
      replace('shade', null); replace('unknown', null);
      return;
    }
    const {features} = shadows;
    replace('shade', L.geoJSON({type: 'FeatureCollection', features: features.filter(f => f.properties.role === 'modelled_shade')}, {
      pane: 'shade', interactive: false, style: {color: '#426b35', fillColor: '#b7c3a4', fillOpacity: 1, weight: .3}}));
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
    replace('detected', detected ? L.circleMarker(swap(detected), {pane: 'access', renderer: layers.current.accessRenderer, radius: 7, color: '#426b35',
      fillColor: '#fff', fillOpacity: 1, weight: 2, dashArray: '3 3'}).bindTooltip('Detected location · not used for routing') : null);
  }, [detected]);
  useEffect(() => {
    if (focus && map.current) map.current.setView(swap(focus.coordinate), Math.max(map.current.getZoom(), 17), {animate: false});
  }, [focus]);
  useLayoutEffect(() => {
    const group = L.featureGroup();
    const addRoute = (route, style, routeRole) => { if (route?.geometry) L.geoJSON(route.geometry, {pane: 'routes', interactive: false, style,routeRole}).addTo(group); };
    addRoute(view?.baseline, {color: '#d99c3a', weight: 6, dashArray: '9 8', opacity: 1},'shortest');
    addRoute(view?.alternative, {color: '#35451f', weight: 4, opacity: 1},'alternative');
    replace('routes', group);
    routeBounds.current = group.getLayers().length ? group.getBounds() : null;
    fitRoutes();
  }, [view]);
  useLayoutEffect(() => {
    const route = emphasizedRoute === 'shortest' ? view?.baseline : emphasizedRoute === 'alternative' ? view?.alternative : null;
    replace('route-emphasis', route?.geometry ? L.geoJSON(route.geometry, {
      pane:'route-emphasis', renderer:layers.current.emphasisRenderer, interactive:false,
      style:{color:emphasizedRoute === 'shortest' ? '#d99c3a' : '#35451f',weight:9,opacity:.95,lineCap:'round',lineJoin:'round',
        dashArray:emphasizedRoute === 'shortest' ? '9 8' : undefined},
    }) : null);
  }, [emphasizedRoute,view]);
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
      L.circleMarker(swap(access), {pane: 'access', renderer: layers.current.accessRenderer, radius: 5, color: '#35451f', fillColor: '#fff', fillOpacity: 1, weight: 2})
        .bindTooltip(`${letter} · Walking access point`).addTo(group);
    }
    replace('access', group);
  }, [view, origin, destination]);
  useEffect(() => {
    const m = map.current;
    const group = L.layerGroup().addTo(m);
    const ranked = labels.filter(place => place.inCoverage).sort((a, b) => b.prominence - a.prominence);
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
      // Do not offer a label underneath a panel/control that intercepts its clicks.
      const container = m.getContainer().getBoundingClientRect();
      const controls = m.getContainer().closest('.workspace').querySelectorAll(
        '.journey-panel,.map-tools-column,.journey-outcome,.map-heading,.map-actions,.map-legend,.sun-dial,.pick-notice,.map-error,.leaflet-control');
      for (const control of controls) {
        const rect = control.getBoundingClientRect();
        if (rect.width && rect.height) occupied.push(L.bounds(
          [rect.left-container.left-5,rect.top-container.top-5],
          [rect.right-container.left+5,rect.bottom-container.top+5]));
      }
      const pixelPaths = paths.map(path => path.map(coordinate => m.latLngToContainerPoint(swap(coordinate))));
      let shown = 0;
      for (const place of ranked) {
        if (shown >= limit) break;
        const latLng = swap(place.coordinate);
        if (!m.getBounds().contains(latLng)) continue;
        const label = document.createElement('button');
        label.type = 'button';
        label.textContent = place.name;
        label.dir = 'auto';
        label.setAttribute('aria-label', `Select ${place.name}`);
        L.DomEvent.disableClickPropagation(label);
        label.addEventListener('click', event => {
          L.DomEvent.stop(event);
          pickRef.current(place.coordinate, place);
        });
        const marker = L.marker(latLng, {pane: 'building-labels', keyboard: false, interactive: true,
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
  }, [labels, view, origin, destination, picking, shadows]);
  useEffect(()=>{
    // Recolour existing vectors without rebuilding geometry or changing the camera.
    const palette=night?{water:'#172c3b',waterEdge:'#35505b',road:'#74838a',known:'#69777e',unknown:'#46565f',edge:'#91a09f',boundary:'#a8b8b1',shortest:'#f4b85e',alternative:'#c3d8a0'}
      :{water:'#cbd6c8',waterEdge:'#b6c5b4',road:'#d9cbb7',known:'#dfd0b9',unknown:'#b8b7ae',edge:'#f9f3e7',boundary:'#68756C',shortest:'#d99c3a',alternative:'#35451f'};
    layers.current.water?.setStyle({color:palette.waterEdge,fillColor:palette.water});
    layers.current.roads?.setStyle({color:palette.road});
    layers.current.buildings?.setStyle(f=>({color:palette.edge,fillColor:f.properties.height_m==null?palette.unknown:palette.known}));
    layers.current.boundary?.setStyle({color:palette.boundary});
    layers.current.routes?.eachLayer(layer=>layer.setStyle({color:palette[layer.options.routeRole]}));
    layers.current['route-emphasis']?.setStyle({color:palette[emphasizedRoute==='shortest'?'shortest':'alternative']});
  },[night,context,buildings,labels,coverage,fitToken,view,emphasizedRoute]);
  return <div ref={host} className={`city-map ${picking ? 'is-picking' : ''}`} aria-label={`Business Bay map${night?' at night':''}. Choose places in the journey panel or pick points on the map.`} />;
}
