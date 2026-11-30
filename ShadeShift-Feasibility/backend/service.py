"""One loaded district, shared shadow cache, bounded concurrent computation."""
import json
import threading
from contextlib import contextmanager

import geopandas as gpd
from shapely import transform
from shapely.geometry import box, mapping

from shadeshift_data.routing_engine import SunlightRouter
from shadeshift_data.departure_optimizer import optimise_departure
from shadeshift_data.solar import SunlightError, timestamp


class EngineBusy(Exception):
    pass


class DistrictService:
    def __init__(self, data_dir):
        self.data_dir = data_dir
        primary = SunlightRouter(data_dir)
        self.engines = {'screening': primary}
        self.shadows = primary.shadows
        self.dataset_id = self.shadows.dataset_id
        self.metadata = self.shadows.metadata
        self.boundary = transform(self.shadows.boundary, primary.router.backward, interleaved=False)
        self.buildings = self.shadows.buildings.to_crs(4326)
        # Small offline geographic context, using only the already prepared sources.
        roads = primary.router.edges[['geometry']].copy()
        roads = roads.loc[~roads.geometry.normalize().to_wkb().duplicated()].to_crs(4326)
        water = gpd.read_file(data_dir / 'water.geojson').to_crs(4326)
        pois = gpd.read_file(data_dir / 'pois.geojson').to_crs(4326)
        self.map_context = dict(roads=json.loads(roads.to_json(drop_id=True)),
                                water=json.loads(water.to_json(drop_id=True)),
                                places=json.loads(pois.to_json(na='null', drop_id=True)),
                                attribution='© OpenStreetMap contributors · ODbL; GBA Zhu et al. 2025 · CC BY-NC 4.0')
        self.lock = threading.Lock()

    @contextmanager
    def computation(self):
        # Cached geometry/state objects are shared; never mutate them concurrently.
        # Fail fast rather than building an unbounded queue of stale slider requests.
        if not self.lock.acquire(blocking=False):
            raise EngineBusy()
        try:
            yield
        finally:
            self.lock.release()

    def engine(self, mode):
        if mode not in self.engines:
            self.engines[mode] = SunlightRouter(self.data_dir, mode, shadow_engine=self.shadows)
        return self.engines[mode]

    def coverage(self):
        return dict(
            metadata=self.metadata,
            boundary=dict(type='Feature', geometry=mapping(self.boundary), properties={'name': 'Business Bay'}),
            bbox=list(self.boundary.bounds), timezone='Asia/Dubai', coordinate_order='longitude,latitude',
            units={'distance': 'metres', 'duration': 'seconds', 'solar_angles': 'degrees'},
            supported_modes=['screening', 'mapped_paths'],
            limits=dict(max_detour_seconds=1800, max_wait_seconds=7200, max_departures=25,
                        step_seconds=[60, 900], max_paths_per_strategy=3,
                        max_snap_m=self.engines['screening'].router.default_max_snap_m,
                        preferred_snap_m=35, max_location_accuracy_m=35,
                        min_solar_elevation_deg=self.shadows.minimum, shadow_bucket_seconds=self.shadows.bucket_seconds),
            structure_review=self.engines['screening'].structure_review,
            limitations=[
                'Computational planning prototype; route access and last-metre connections are unverified.',
                'Road centre lines may differ from actual sidewalks; mapped_paths has disconnected coverage.',
                'Heights and shadows are estimates. Unknown structures/heights stay visible.',
                'Sun bounds assume mapped geometry and the known-building model; not confidence intervals.',
                'No field-verified sunlight reduction, navigation or medical safety guarantee.',
            ],
        )

    def buildings_geojson(self, bbox=None):
        region = self.boundary if bbox is None else box(*bbox).intersection(self.boundary)
        frame = self.buildings.iloc[self.buildings.sindex.query(region, predicate='intersects')]
        # GeoPandas converts missing attributes to JSON null; all existing provenance is retained.
        return json.loads(frame.to_json(na='null', drop_id=True))

    def shadows_geojson(self, value, scenario, bbox=None):
        dt = timestamp(value)
        state = self.shadows.state(dt, scenario)
        backward = self.engines['screening'].router.backward
        region = box(*bbox).intersection(self.boundary) if bbox else self.boundary
        features = []
        for role, key in [('modelled_shade', 'shade'), ('unknown_building_influence', 'unknown')]:
            geometry = transform(state[key], backward, interleaved=False).intersection(region)
            if not geometry.is_empty:
                features.append(dict(type='Feature', properties=dict(role=role), geometry=mapping(geometry)))
        return dict(
            type='FeatureCollection', features=features, state=state['state'],
            requested_timestamp=dt.isoformat(), solar=state['solar'],
            height_scenario=scenario, receiver_elevation_m=0,
            bucket_seconds=self.shadows.bucket_seconds,
            maximum_bucket_offset_seconds=self.shadows.bucket_seconds / 2,
            interpretation='Ground-plane snapshot; unknown influence is not predicted shade. Route exposure changes during walking.',
        )

    def compare(self, request):
        return self.engine(request.mode).compare(
            request.origin, request.destination, request.departure,
            request.max_detour_seconds, request.arrival_deadline, request.height_scenario,
        )

    def depart(self, request):
        return optimise_departure(
            self.engine(request.mode), request.origin, request.destination,
            request.earliest_departure, request.arrival_deadline, request.latest_departure,
            request.max_detour_seconds, request.max_wait_seconds,
            request.step_seconds, request.waiting_penalty,
        )


def parse_bbox(value):
    if value is None:
        return None
    try:
        coords = [float(v) for v in value.split(',')]
        import math
        if len(coords) != 4 or not all(math.isfinite(v) for v in coords):
            raise ValueError()
        west, south, east, north = coords
        if not (-180 <= west < east <= 180 and -90 <= south < north <= 90):
            raise ValueError()
        return coords
    except (ValueError, TypeError):
        raise SunlightError('invalid_bbox', 'Use west,south,east,north in WGS84 with increasing finite bounds') from None
