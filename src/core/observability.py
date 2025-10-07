"""
Production-grade observability setup with structured logging and OpenTelemetry.

Follows enterprise patterns with console output (like .NET's built-in OTEL).
All instrumentation goes to console/structured logs for development and debugging.
"""

from __future__ import annotations

import logging
import sys
from typing import Any

import structlog
from opentelemetry import metrics, trace
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.instrumentation.logging import LoggingInstrumentor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import (
    ConsoleMetricExporter,
    PeriodicExportingMetricReader,
)
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter


def setup_logging() -> None:
    """
    Setup structured logging with JSON output.

    Follows Python Rule 7.2: Structured logs in JSON using structlog
    """
    # Configure structlog for JSON structured logging
    structlog.configure(
        processors=[
            # Add log level
            structlog.stdlib.add_log_level,
            # Add timestamp
            structlog.processors.TimeStamper(fmt="iso"),
            # Add caller info
            structlog.processors.add_log_level,
            # Stack info for exceptions
            structlog.processors.StackInfoRenderer(),
            # Format exceptions
            structlog.dev.set_exc_info,
            # JSON serializer
            structlog.processors.JSONRenderer(),
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    # Configure standard logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=logging.INFO,
    )

    # Disable noisy loggers
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)


def setup_tracing() -> None:
    """
    Setup OpenTelemetry tracing with console exporter.

    Follows Python Rule 7.4: OpenTelemetry for tracing
    """
    # Create resource with service info
    resource = Resource.create(
        {
            "service.name": "ai-travel-planning",
            "service.version": "0.1.0",
            "service.instance.id": "local-dev",
        }
    )

    # Setup tracer provider
    provider = TracerProvider(resource=resource)

    # Console span processor for development
    processor = BatchSpanProcessor(ConsoleSpanExporter())
    provider.add_span_processor(processor)

    # Set as global tracer provider
    trace.set_tracer_provider(provider)


def setup_metrics() -> None:
    """
    Setup OpenTelemetry metrics with console exporter.

    Follows Python Rule 7.5: Metrics via OpenTelemetry
    """
    # Create resource
    resource = Resource.create(
        {
            "service.name": "ai-travel-planning",
            "service.version": "0.1.0",
        }
    )

    # Console metric reader for development
    reader = PeriodicExportingMetricReader(
        exporter=ConsoleMetricExporter(),
        export_interval_millis=60000,  # Export every 60 seconds
    )

    # Setup meter provider
    provider = MeterProvider(resource=resource, metric_readers=[reader])
    metrics.set_meter_provider(provider)


def setup_instrumentation() -> None:
    """
    Setup automatic instrumentation for FastAPI, HTTPX, and logging.

    Follows AI Agent Rule 12.1: Instrument every LLM call, tool call, and step
    """
    # Instrument logging to correlate with traces
    LoggingInstrumentor().instrument()

    # Instrument HTTPX for LLM calls
    HTTPXClientInstrumentor().instrument()

    # Note: FastAPI instrumentation will be done in app.py after app creation


def init_observability() -> None:
    """
    Initialize all observability components.

    Call this during application startup.
    """
    setup_logging()
    setup_tracing()
    setup_metrics()
    setup_instrumentation()


def get_logger(name: str) -> Any:
    """
    Get a structured logger instance.

    Args:
        name: Logger name (usually __name__)

    Returns:
        Structured logger with JSON output
    """
    return structlog.get_logger(name)


def get_tracer(name: str) -> trace.Tracer:
    """
    Get a tracer instance for creating spans.

    Args:
        name: Tracer name (usually __name__)

    Returns:
        OpenTelemetry tracer
    """
    return trace.get_tracer(name)


def get_meter(name: str) -> metrics.Meter:
    """
    Get a meter instance for creating metrics.

    Args:
        name: Meter name (usually __name__)

    Returns:
        OpenTelemetry meter
    """
    return metrics.get_meter(name)
