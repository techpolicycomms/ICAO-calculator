from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from starlette.responses import JSONResponse

from .config import get_settings
from .errors import install_handlers
from .observability import install as install_observability
from .routers import admin as admin_router
from .routers import auth as auth_router
from .routers import cabin_overrides as cabin_router
from .routers import calc as calc_router
from .routers import exports as exports_router
from .routers import flights as flights_router
from .routers import inventories as inv_router
from .routers import reference as ref_router
from .routers import templates as templates_router
from .routers import transition as trans_router


_settings = get_settings()
limiter = Limiter(key_func=get_remote_address, default_limits=[_settings.rate_limit_default])


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    yield


app = FastAPI(
    title="icec-web API",
    version="0.2.0",
    description=(
        "Unofficial open-source REST API for the ICAO ICEC v6 air-travel "
        "emissions methodology."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_middleware(
    CORSMiddleware,
    allow_origins=_settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request, exc) -> JSONResponse:  # type: ignore[no-untyped-def]
    return JSONResponse(
        status_code=429,
        content={
            "type": "https://icec.example/errors/rate_limited",
            "title": "Too Many Requests",
            "status": 429,
            "detail": str(exc.detail),
            "code": "rate_limited",
        },
        media_type="application/problem+json",
    )


install_handlers(app)
install_observability(app)


app.include_router(admin_router.router)
app.include_router(auth_router.router)
app.include_router(cabin_router.router)
app.include_router(calc_router.router)
app.include_router(inv_router.router)
app.include_router(exports_router.router)
app.include_router(flights_router.router)
app.include_router(ref_router.router)
app.include_router(templates_router.router)
app.include_router(trans_router.router)


class Health(BaseModel):
    status: str
    service: str
    version: str


class Root(BaseModel):
    name: str
    version: str
    docs: str
    disclaimer: str


@app.get("/health", response_model=Health, tags=["meta"])
def health() -> Health:
    return Health(status="ok", service="icec-backend", version=app.version)


@app.get("/", response_model=Root, tags=["meta"])
def root() -> Root:
    return Root(
        name=app.title,
        version=app.version,
        docs="/docs",
        disclaimer=(
            "Unofficial implementation of ICAO ICEC v6 methodology. "
            "For official UN reporting, consult icao.int."
        ),
    )
