"""Great-circle distance + ICAO route-correction factor.

ICEC adds a small kilometre-based correction on top of pure great-circle
distance to account for Air Traffic Service routes, holding patterns,
and weather-driven detours. Numbers here mirror the documented v6
piecewise table; if the licensed CSVs ship a different table, swap in
the values via a future `data/v6.0/correction.csv`.
"""
from __future__ import annotations

import math


EARTH_RADIUS_KM: float = 6371.0088


def great_circle_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Haversine great-circle distance in kilometres.

    Inputs in decimal degrees. Output is non-negative and symmetric.
    """
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(a))


def correction_km(gcd_km: float) -> float:
    """ICAO route-correction supplement.

    CALIBRATION REQUIRED: replace with the table from the licensed
    distribution if it differs. Current piecewise schedule:

        gcd <  550 km -> +50 km
        550 <= gcd < 5500 -> +100 km
        gcd >= 5500 -> +125 km
    """
    if gcd_km < 0:
        raise ValueError("gcd_km must be non-negative")
    if gcd_km < 550:
        return 50.0
    if gcd_km < 5500:
        return 100.0
    return 125.0


def route_distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    gcd = great_circle_km(lat1, lon1, lat2, lon2)
    return gcd + correction_km(gcd)
