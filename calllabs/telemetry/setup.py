import os
import logging
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter, SimpleSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from calllabs.telemetry.span_logger import StructuredSpanLogger

log = logging.getLogger(__name__)

def setup_telemetry(app=None, service_name: str | None = None) -> None:
    name     = service_name or os.getenv("OTEL_SERVICE_NAME", "calllabs-api")
    endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "").strip()
    console  = os.getenv("OTEL_CONSOLE_EXPORT", "false").lower() == "true"

    resource = Resource.create({"service.name": name})
    provider = TracerProvider(resource=resource)
    # 1. Always: structured JSON log
    provider.add_span_processor(SimpleSpanProcessor(StructuredSpanLogger()))
    log.info("OpenTelemetry → StructuredSpanLogger (JSON log) enabled")
    # 2. Optional: send to Jaeger / Grafana Tempo
    if endpoint:
        provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=endpoint, insecure=True)))
        log.info("OpenTelemetry → OTLP exporter at %s", endpoint)
    if console:
        provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))
        log.info("OpenTelemetry → ConsoleSpanExporter enabled")
    trace.set_tracer_provider(provider)
    if app:
        FastAPIInstrumentor.instrument_app(app,excluded_urls="docs,openapi.json,redoc,heartbeat",)
        log.info("OpenTelemetry → FastAPI auto-instrumentation enabled")