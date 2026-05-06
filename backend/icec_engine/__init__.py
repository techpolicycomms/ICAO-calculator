"""Pure, framework-agnostic ICAO ICEC v6 calculation engine.

Public surface:

    from icec_engine import (
        compute_route_co2_v6,
        charter_by_aircraft, charter_by_passenger, charter_by_fuel,
        map_letter, map_letters,
        load_reference_data,
        Methodology, RouteResult,
    )
"""
from __future__ import annotations

from .cabin_mapping import (
    DEFAULT_MAP,
    MappingDecision,
    MappingDiff,
    map_letter,
    map_letters,
)
from .charter import (
    CharterResult,
    charter_by_aircraft,
    charter_by_fuel,
    charter_by_passenger,
)
from .data_loader import ReferenceData, load_reference_data
from .errors import (
    CabinUnavailableError,
    IcecError,
    InvalidFuelInputError,
    NoScheduleError,
    RailStationNotSupportedError,
    UnknownAircraftError,
    UnknownAirportError,
)
from .route import compute_route_co2_v5_two_cabin, compute_route_co2_v6
from .transition import (
    FlightInput,
    RecalculationReport,
    TransitionCoefficients,
    conversion_coefficients,
    recalculate,
)
from .types import (
    CABIN_CLASSES,
    Aircraft,
    Airport,
    CabinAllocation,
    CabinClass,
    Methodology,
    RouteResult,
    Schedule,
)

__version__ = "0.1.0"

__all__ = [
    "DEFAULT_MAP",
    "MappingDecision",
    "MappingDiff",
    "map_letter",
    "map_letters",
    "CharterResult",
    "charter_by_aircraft",
    "charter_by_fuel",
    "charter_by_passenger",
    "ReferenceData",
    "load_reference_data",
    "CabinUnavailableError",
    "IcecError",
    "InvalidFuelInputError",
    "NoScheduleError",
    "RailStationNotSupportedError",
    "UnknownAircraftError",
    "UnknownAirportError",
    "compute_route_co2_v5_two_cabin",
    "compute_route_co2_v6",
    "FlightInput",
    "RecalculationReport",
    "TransitionCoefficients",
    "conversion_coefficients",
    "recalculate",
    "CABIN_CLASSES",
    "Aircraft",
    "Airport",
    "CabinAllocation",
    "CabinClass",
    "Methodology",
    "RouteResult",
    "Schedule",
]
