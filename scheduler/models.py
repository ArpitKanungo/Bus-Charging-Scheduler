# This is the part of data layer that defines the structure/shape of the data and safely imports it.

from pydantic import BaseModel, Field
from typing import List, Optional


class WeightsConfig(BaseModel):
    individual_wait: float = 1.0
    operator_smoothness: float = 1.0
    overall_network: float = 1.0


class StationConfig(BaseModel):
    id: str
    chargers: int = 1
    is_endpoint: bool = False


class SegmentConfig(BaseModel):
    from_station: str
    to_station: str
    distance_km: float


class NetworkConfig(BaseModel):
    route_name: str
    stations: List[StationConfig]
    segments: List[SegmentConfig]


class BusInput(BaseModel):
    id: str
    operator: str
    direction: str
    departure_time_mins: int
    battery_range_km: float = 240.0
    charge_time_mins: int = 25


class ScenarioConfig(BaseModel):
    scenario_name: str
    weights: WeightsConfig
    network: NetworkConfig
    buses: List[BusInput]
