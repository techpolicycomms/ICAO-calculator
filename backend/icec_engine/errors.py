"""Typed errors returned by the engine.

Every error mirrors the wording of the ICEC v6 Excel tool (user guide
pp. 11–12) so the wider system can surface identical messages to users.
"""
from __future__ import annotations


class IcecError(Exception):
    """Base class for all engine errors."""

    code: str = "icec_error"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class UnknownAirportError(IcecError):
    code = "unknown_airport"


class RailStationNotSupportedError(IcecError):
    """Raised for codes like XPG, QKL, ZWS, ZDG (railway stations)."""

    code = "rail_not_supported"


class NoScheduleError(IcecError):
    code = "no_schedule"


class CabinUnavailableError(IcecError):
    """Raised when a cabin is not configured on any operating aircraft."""

    code = "cabin_unavailable"


class UnknownAircraftError(IcecError):
    code = "unknown_aircraft"


class InvalidFuelInputError(IcecError):
    code = "invalid_fuel_input"
