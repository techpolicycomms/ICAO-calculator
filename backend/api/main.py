from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(
    title="icec-web API",
    version="0.0.1",
    description=(
        "Unofficial open-source REST API for the ICAO ICEC v6 air-travel "
        "emissions methodology. This is the Phase 0 bootstrap; calculation "
        "endpoints land in Phase 2."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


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
