"""OpenTelemetry + Sentry + structlog wiring.

All three are opt-in via env: imports are lazy so the dev stack runs
without OTel collectors or Sentry DSNs.
"""
from __future__ import annotations

import logging
import os

import structlog
from fastapi import FastAPI


def install(app: FastAPI) -> None:
    _configure_structlog()
    _maybe_install_sentry()
    _maybe_install_otel(app)


def _configure_structlog() -> None:
    logging.basicConfig(level=os.getenv("ICEC_LOG_LEVEL", "INFO"))
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.stdlib.BoundLogger,
    )


def _maybe_install_sentry() -> None:
    dsn = os.getenv("SENTRY_DSN")
    if not dsn:
        return
    try:
        import sentry_sdk
        from sentry_sdk.integrations.fastapi import FastApiIntegration
        from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration

        sentry_sdk.init(
            dsn=dsn,
            traces_sample_rate=float(os.getenv("SENTRY_TRACES_SAMPLE_RATE", "0.1")),
            environment=os.getenv("ICEC_ENV", "development"),
            integrations=[FastApiIntegration(), SqlalchemyIntegration()],
        )
    except ImportError:
        # sentry-sdk is optional in the base distribution; install with
        # `pip install sentry-sdk[fastapi,sqlalchemy]` to activate.
        pass


def _maybe_install_otel(app: FastAPI) -> None:
    endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT")
    if not endpoint:
        return
    try:
        from opentelemetry import trace
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
        from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
        from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor

        resource = Resource.create(
            {"service.name": "icec-backend", "service.version": app.version}
        )
        provider = TracerProvider(resource=resource)
        provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=endpoint)))
        trace.set_tracer_provider(provider)
        FastAPIInstrumentor.instrument_app(app)
        SQLAlchemyInstrumentor().instrument()
    except ImportError:
        pass
