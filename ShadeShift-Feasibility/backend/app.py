"""Run: python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000"""
import logging
import os
import pathlib
import time
import uuid
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool
from starlette.exceptions import HTTPException

from shadeshift_data.routing import RoutingError
from shadeshift_data.solar import SunlightError
from .models import APIError, APIResult, DepartureRequest, RouteRequest, Scenario
from .service import DistrictService, EngineBusy, parse_bbox
from .conditions import ConditionsService

ROOT = pathlib.Path(__file__).resolve().parents[1]
logger = logging.getLogger('shadeshift.api')


def create_app(data_dir=None, service_factory=DistrictService, conditions_factory=ConditionsService):
    directory = pathlib.Path(data_dir or os.environ.get('SHADESHIFT_DATA_DIR', ROOT / 'data/processed/district'))

    @asynccontextmanager
    async def lifespan(app):
        # Startup fails clearly if the prepared local package is missing. No hidden download.
        app.state.service = await run_in_threadpool(service_factory, directory)
        app.state.conditions = conditions_factory()
        yield
        app.state.service = None

    app = FastAPI(title='ShadeShift sunlight API', version='0.1.0', lifespan=lifespan,
                  description='Local Business Bay planning API. WGS84 lon/lat; metres and seconds; offset-aware ISO times. Predictions retain unknowns.',
                  responses={422: {'model': APIError}, 503: {'model': APIError}, 500: {'model': APIError}})
    origins = os.environ.get('SHADESHIFT_CORS_ORIGINS', 'http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000')

    @app.middleware('http')
    async def identify(request, call_next):
        request.state.request_id = uuid.uuid4().hex
        started = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:
            logger.exception('Request %s failed', request.state.request_id)
            response = error(request, 500, 'internal_error', 'Calculation failed; see the local server log with this request ID')
        response.headers['X-Request-ID'] = request.state.request_id
        response.headers['X-Elapsed-Seconds'] = f'{time.perf_counter()-started:.3f}'
        response.headers['Cache-Control'] = 'no-store'
        return response

    def error(request, status, code, message, details=None, headers=None):
        return JSONResponse(status_code=status, content=dict(
            request_id=request.state.request_id, error=dict(code=code, message=message, details=details)), headers=headers)

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request, exc):
        details = [dict(location=list(e['loc']), message=e['msg'], type=e['type']) for e in exc.errors()]
        return error(request, 422, 'invalid_request', 'Check the request fields', details)

    @app.exception_handler(SunlightError)
    async def sunlight_error(request, exc):
        return error(request, 422, exc.code, str(exc))

    @app.exception_handler(RoutingError)
    async def routing_error(request, exc):
        return error(request, 422, exc.code, str(exc), exc.details)

    @app.exception_handler(EngineBusy)
    async def busy(request, exc):
        return error(request, 503, 'engine_busy', 'Another calculation is running; retry after it finishes', headers={'Retry-After': '2'})

    @app.exception_handler(HTTPException)
    async def http_error(request, exc):
        return error(request, exc.status_code, 'http_error', str(exc.detail), headers=exc.headers)

    def response(request, result):
        return dict(request_id=request.state.request_id, dataset_id=request.app.state.service.dataset_id, result=result)

    def calculate(request, action, *args):
        service = request.app.state.service
        with service.computation():
            return response(request, getattr(service, action)(*args))

    @app.get('/health')
    def health(request: Request):
        return dict(status='ready', dataset_id=request.app.state.service.dataset_id, api_version='0.1.0')

    @app.get('/api/coverage', response_model=APIResult)
    def coverage(request: Request):
        return response(request, request.app.state.service.coverage())

    @app.get('/api/conditions', response_model=APIResult)
    def conditions(request: Request):
        """Optional today/current forecast context, independent of engine busy state."""
        return response(request, request.app.state.conditions.get())

    @app.get('/api/buildings', response_model=APIResult)
    def buildings(request: Request, bbox: str | None = None):
        """District-intersecting footprints with original height/source/quality properties."""
        return calculate(request, 'buildings_geojson', parse_bbox(bbox))

    @app.get('/api/map-context', response_model=APIResult)
    def map_context(request: Request):
        """Cached road geometry, water and source POIs for the offline vector map."""
        return response(request, request.app.state.service.map_context)

    @app.get('/api/shadows', response_model=APIResult)
    def shadows(request: Request, timestamp: Annotated[str, Query(description='ISO 8601 timestamp with UTC offset')],
                height_scenario: Scenario = 'central', bbox: str | None = None):
        """Ground-plane shade and separate unknown-influence features; WGS84 GeoJSON."""
        return calculate(request, 'shadows_geojson', timestamp, height_scenario, parse_bbox(bbox))

    @app.post('/api/routes/compare', response_model=APIResult)
    def compare(request: Request, body: RouteRequest):
        """Same-departure baseline/candidates; preserve null recommendations and bounds."""
        return calculate(request, 'compare', body)

    @app.post('/api/departures/optimise', response_model=APIResult)
    def depart(request: Request, body: DepartureRequest):
        """Bounded departure search; preserve deadline, detour and waiting constraints."""
        return calculate(request, 'depart', body)

    # Serve the optional built map from this same local origin; API routes stay separate.
    frontend = ROOT / 'frontend/dist'
    if (frontend / 'index.html').exists():
        app.mount('/assets', StaticFiles(directory=frontend / 'assets'), name='frontend-assets')

    @app.get('/', include_in_schema=False)
    def index():
        if not (frontend / 'index.html').exists():
            raise HTTPException(503, 'Build the frontend first: run npm install and npm run build in frontend/')
        return FileResponse(frontend / 'index.html')

    # Wrap the request/error middleware so structured failures retain CORS headers too.
    app.add_middleware(CORSMiddleware, allow_origins=[v.strip() for v in origins.split(',') if v.strip()],
                       allow_methods=['GET', 'POST'], allow_headers=['Content-Type'],
                       expose_headers=['X-Request-ID', 'X-Elapsed-Seconds', 'Retry-After'])
    return app


app = create_app()
