"""Public request contract: WGS84 lon/lat, seconds, offset-aware ISO times."""
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from shadeshift_data.solar import timestamp

Longitude = Annotated[float, Field(ge=-180, le=180, allow_inf_nan=False, strict=True)]
Latitude = Annotated[float, Field(ge=-90, le=90, allow_inf_nan=False, strict=True)]
Coordinate = tuple[Longitude, Latitude]
Mode = Literal['screening', 'mapped_paths']
Scenario = Literal['central', 'lower', 'upper']


class JourneyRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    origin: Coordinate = Field(description='[longitude, latitude], WGS84')
    destination: Coordinate = Field(description='[longitude, latitude], WGS84')
    mode: Mode = 'screening'
    max_detour_seconds: float = Field(default=120, ge=0, le=1800, allow_inf_nan=False, strict=True)


class RouteRequest(JourneyRequest):
    departure: str = Field(description='ISO 8601 with explicit UTC offset')
    arrival_deadline: str | None = None
    height_scenario: Scenario = 'central'

    @field_validator('departure', 'arrival_deadline')
    @classmethod
    def validate_time(cls, value):
        return timestamp(value).isoformat() if value is not None else None


class DepartureRequest(JourneyRequest):
    earliest_departure: str
    arrival_deadline: str
    latest_departure: str | None = None
    max_wait_seconds: float = Field(default=1800, ge=0, le=7200, allow_inf_nan=False, strict=True)
    step_seconds: int = Field(default=300, ge=60, le=900, strict=True)
    waiting_penalty: float = Field(default=.25, ge=0, le=10, allow_inf_nan=False, strict=True)

    @field_validator('earliest_departure', 'arrival_deadline', 'latest_departure')
    @classmethod
    def validate_time(cls, value):
        return timestamp(value).isoformat() if value is not None else None


class APIResult(BaseModel):
    request_id: str
    dataset_id: str
    result: dict[str, Any]


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: list[dict[str, Any]] | None = None


class APIError(BaseModel):
    request_id: str
    error: ErrorDetail
