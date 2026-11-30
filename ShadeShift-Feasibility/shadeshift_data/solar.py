"""Timezone-aware astronomical positions and explicitly bounded daylight support."""
import datetime,math
from zoneinfo import ZoneInfo
from astral import Observer
from astral.sun import elevation,azimuth

class SunlightError(ValueError):
    def __init__(self,code,message):super().__init__(message);self.code=code

def timestamp(value):
    try:result=datetime.datetime.fromisoformat(value) if isinstance(value,str) else value
    except (TypeError,ValueError) as e:raise SunlightError('invalid_timestamp','Use an ISO 8601 timestamp with a UTC offset') from e
    if not isinstance(result,datetime.datetime) or result.tzinfo is None or result.utcoffset() is None:
        raise SunlightError('invalid_timestamp','Timestamp must include a UTC offset, e.g. +04:00')
    return result.astimezone(ZoneInfo('Asia/Dubai'))

def solar_position(value,latitude,longitude,min_elevation=25):
    dt=timestamp(value);observer=Observer(latitude,longitude)
    el=elevation(observer,dt);az=azimuth(observer,dt)
    if not math.isfinite(el+az):raise SunlightError('invalid_solar_position','Solar library returned an invalid position')
    state='night' if el<=0 else 'supported_daylight' if el>=min_elevation else 'unsupported_low_sun'
    return dict(timestamp=dt.isoformat(),elevation_deg=el,azimuth_deg=az,shadow_bearing_deg=(az+180)%360,state=state)
