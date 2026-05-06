"""Map engine errors to RFC 7807 problem details responses."""
from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from icec_engine.errors import (
    CabinUnavailableError,
    IcecError,
    InvalidFuelInputError,
    NoScheduleError,
    RailStationNotSupportedError,
    UnknownAircraftError,
    UnknownAirportError,
)


_STATUS = {
    UnknownAirportError: 422,
    UnknownAircraftError: 422,
    RailStationNotSupportedError: 422,
    NoScheduleError: 404,
    CabinUnavailableError: 422,
    InvalidFuelInputError: 422,
}


async def icec_error_handler(request: Request, exc: IcecError) -> JSONResponse:
    status_code = _STATUS.get(type(exc), 400)
    return JSONResponse(
        status_code=status_code,
        content={
            "type": f"https://icec.example/errors/{exc.code}",
            "title": exc.code.replace("_", " ").title(),
            "status": status_code,
            "detail": exc.message,
            "code": exc.code,
            "instance": str(request.url),
        },
        media_type="application/problem+json",
    )


def install_handlers(app: FastAPI) -> None:
    app.add_exception_handler(IcecError, icec_error_handler)
