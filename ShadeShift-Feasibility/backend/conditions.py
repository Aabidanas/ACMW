"""Optional, cached forecast context. Never used by the shadow/routing engine."""
import datetime as dt
import math
import threading
import time
from zoneinfo import ZoneInfo

import requests

DUBAI = ZoneInfo('Asia/Dubai')
URL = 'https://api.open-meteo.com/v1/forecast'
PARAMS = dict(latitude=25.1888, longitude=55.2705, current='cloud_cover,is_day',
              daily='uv_index_max', timezone='Asia/Dubai', forecast_days=1)


def _number(value, lo, hi):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and lo <= value <= hi


def normalise_conditions(payload, now):
    """Reject wrong dates/stale forecast steps rather than label them today's data."""
    now = now.astimezone(DUBAI)
    if payload.get('timezone') != 'Asia/Dubai':
        raise ValueError('Unexpected forecast timezone')
    current, daily = payload['current'], payload['daily']
    valid = dt.datetime.fromisoformat(current['time']).replace(tzinfo=DUBAI)
    if not -20 * 60 <= (now - valid).total_seconds() <= 60 * 60:
        raise ValueError('Current forecast timestamp is stale')
    today = now.date().isoformat()
    index = daily['time'].index(today)
    uv, cloud, is_day = daily['uv_index_max'][index], current['cloud_cover'], current['is_day']
    if not _number(cloud, 0, 100) or is_day not in (0, 1) or (uv is not None and not _number(uv, 0, 30)):
        raise ValueError('Invalid conditions values')
    sky = 'Night' if not is_day else 'Sunny' if cloud < 20 else 'Partly cloudy' if cloud <= 50 else 'Mostly cloudy' if cloud <= 80 else 'Overcast'
    return dict(status='available', location='Business Bay', date=today, timezone='Asia/Dubai',
                valid_at=valid.isoformat(), fetched_at=now.isoformat(), cloud_cover_percent=cloud,
                is_day=bool(is_day), sky=sky, uv_index_max=uv, uv_kind='daily_max_forecast',
                source='Open-Meteo', source_url='https://open-meteo.com/', licence='CC BY 4.0',
                interpretation='Sky label derived from forecast cloud cover; UV is today\'s maximum forecast, not a sensor reading.')


class ConditionsService:
    def __init__(self, fetcher=None, now=None, monotonic=None):
        self.fetcher = fetcher or self._fetch
        self.now = now or (lambda: dt.datetime.now(DUBAI))
        self.monotonic = monotonic or time.monotonic
        self.lock = threading.Lock()
        self.cached = None
        self.expires = 0

    @staticmethod
    def _fetch():
        response = requests.get(URL, params=PARAMS, timeout=(3, 5))
        response.raise_for_status()
        return response.json()

    def get(self):
        now = self.now().astimezone(DUBAI)
        today = now.date().isoformat()
        if self.cached and self.cached['date'] == today and self.monotonic() < self.expires:
            return self.cached
        if not self.lock.acquire(blocking=False):
            return dict(status='unavailable', date=today, reason='refresh_in_progress', source='Open-Meteo')
        try:
            # A second reader may have refreshed while this caller checked the lock.
            if self.cached and self.cached['date'] == today and self.monotonic() < self.expires:
                return self.cached
            try:
                self.cached = normalise_conditions(self.fetcher(), now)
                self.expires = self.monotonic() + 15 * 60
            except (requests.RequestException, ValueError, KeyError, TypeError, IndexError, AttributeError):
                self.cached = dict(status='unavailable', date=today, reason='forecast_unavailable', source='Open-Meteo')
                self.expires = self.monotonic() + 60
            return self.cached
        finally:
            self.lock.release()
