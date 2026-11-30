import {withinBoundary} from './model.js';

const normalize = value => value.normalize('NFKC').toLowerCase().replace(/\s+/g, ' ').trim();

export function mapSelection(coordinate, place, endpoint, boundary) {
  return {...place, coordinate: [...coordinate],
    name: place?.name || (endpoint === 'origin' ? 'Selected start' : 'Selected destination'),
    inCoverage: !boundary || withinBoundary(coordinate, boundary)};
}

export const mapEndpoint = (picking, activeEndpoint) => picking || activeEndpoint || 'origin';

// Find an interior point on a horizontal cross-section, including holes. A
// bounding-box centre can land outside a concave footprint or inside a courtyard.
function footprintAnchor(geometry) {
  const parts = geometry.type === 'Polygon' ? [geometry.coordinates] : geometry.coordinates;
  let best = null;
  for (const rings of parts) {
    const outer = rings[0];
    const ys = [...new Set(outer.map(([, y]) => y))].sort((a, b) => a - b);
    const y = (ys[0] + ys.at(-1)) / 2;
    const crossings = [];
    for (const ring of rings) {
      for (let i = 1; i < ring.length; i++) {
        const [x1, y1] = ring[i - 1], [x2, y2] = ring[i];
        if ((y1 > y) !== (y2 > y)) crossings.push(x1 + (y - y1) * (x2 - x1) / (y2 - y1));
      }
    }
    crossings.sort((a, b) => a - b);
    for (let i = 1; i < crossings.length; i += 2) {
      const width = crossings[i] - crossings[i - 1];
      const size = width * (ys.at(-1) - ys[0]);
      if (size > (best?.size ?? 0)) best = {coordinate: [crossings[i - 1] + width / 2, y], size};
    }
  }
  return best;
}

export function districtPlaces(buildings, places, boundary) {
  const entries = [];
  for (const feature of [...(buildings?.features || []), ...(places?.features || [])]) {
    const p = feature.properties;
    const names = [...new Set([p.name_en, p.name, p['name:ar'], p.alt_name]
      .flatMap(name => typeof name === 'string' ? name.split(';').map(s => s.trim()).filter(Boolean) : []))];
    if (!names.length) continue;
    const isBuilding = feature.geometry.type !== 'Point';
    const anchor = isBuilding ? footprintAnchor(feature.geometry) : {coordinate: feature.geometry.coordinates, size: 0};
    if (!anchor) continue;
    const {coordinate, size} = anchor;
    const id = isBuilding ? `building:${p.building_id}` : `place:${p.osm_id}`;
    const kind = isBuilding ? (p.building && p.building !== 'yes' ? `${p.building} building` : 'Building') : p.kind || 'Mapped place';
    const detail = [kind.replaceAll('_', ' '), p['addr:street'], p.level != null ? `Level ${p.level}` : '',
      `${coordinate[1].toFixed(5)}, ${coordinate[0].toFixed(5)}`].filter(Boolean).join(' · ');
    entries.push({id, name: names[0], names, searchNames: names.map(normalize), coordinate, detail, isBuilding,
      inCoverage: !boundary || withinBoundary(coordinate, boundary),
      prominence: (Number(p.height_m) || 0) + Math.sqrt(size) * 100000 - (p.is_part ? 100 : 0)});
  }
  return entries;
}

export function searchPlaces(entries, query) {
  const q = normalize(query);
  if (!q) return [];
  const matches = [];
  for (const entry of entries) {
    const relevance = Math.min(...entry.searchNames.map(name => name === q ? 0 : name.startsWith(q) ? 1 : name.includes(q) ? 2 : Infinity));
    if (Number.isFinite(relevance)) matches.push({entry, relevance});
  }
  return matches.sort((a, b) => a.relevance - b.relevance || a.entry.name.localeCompare(b.entry.name)).map(match => match.entry);
}
