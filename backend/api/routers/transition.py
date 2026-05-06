from __future__ import annotations

from fastapi import APIRouter, Depends

from icec_engine import (
    FlightInput,
    conversion_coefficients,
    recalculate,
)

from ..deps import Principal, get_current_principal
from ..schemas import (
    ConversionCoefficientsRequest,
    ConversionCoefficientsResponse,
    RecalculateRequest,
    RecalculateResponse,
)
from ..schemas.transition import CabinTotals


router = APIRouter(prefix="/v1/transition", tags=["transition"])


def _to_engine(items) -> list[FlightInput]:
    return [
        FlightInput(origin=i.origin, destination=i.destination, cabin=i.cabin, passengers=i.passengers)
        for i in items
    ]


@router.post("/recalculate", response_model=RecalculateResponse)
def post_recalculate(
    body: RecalculateRequest,
    _: Principal = Depends(get_current_principal),
) -> RecalculateResponse:
    r = recalculate(_to_engine(body.flights))
    return RecalculateResponse(
        total_co2_v6_kg=r.total_co2_v6_kg,
        total_co2_v5_kg=r.total_co2_v5_kg,
        delta_kg=r.delta_kg,
        delta_pct=r.delta_pct,
        per_cabin_v6_kg=CabinTotals(**r.per_cabin_v6_kg),
        per_cabin_v5_kg=CabinTotals(**r.per_cabin_v5_kg),
        flights_evaluated=r.flights_evaluated,
        flights_skipped=r.flights_skipped,
    )


@router.post("/coefficients", response_model=ConversionCoefficientsResponse)
def post_coefficients(
    body: ConversionCoefficientsRequest,
    _: Principal = Depends(get_current_principal),
) -> ConversionCoefficientsResponse:
    c = conversion_coefficients(_to_engine(body.sample))
    return ConversionCoefficientsResponse(
        per_cabin=c.per_cabin,
        per_cabin_residual_pct=c.per_cabin_residual_pct,
        sample_size=c.sample_size,
        note=c.note,
    )
