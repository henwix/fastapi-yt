from fastapi import FastAPI
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.asyncio import AsyncioInstrumentor
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPX2ClientInstrumentor
from opentelemetry.instrumentation.logging import LoggingInstrumentor
from opentelemetry.instrumentation.redis import RedisInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

from app.core.configs import settings
from app.infrastructure.observability.prometheus import PrometheusMiddleware, metrics
from app.infrastructure.redis.client import get_redis_client
from app.infrastructure.sqlalchemy.config import create_engine


def init_resource(service_name: str) -> Resource:
    return Resource.create(
        {
            'service.name': service_name,
        }
    )


def init_tracer_provider(resource: Resource) -> TracerProvider:
    provider = TracerProvider(resource=resource)
    exporter = OTLPSpanExporter(endpoint=settings.grafana_otlp_grpc_endpoint, insecure=True)
    processor = BatchSpanProcessor(span_exporter=exporter)

    provider.add_span_processor(processor)
    trace.set_tracer_provider(provider)
    return provider


def setup_otel(app: FastAPI) -> None:
    resource = init_resource(service_name=settings.grafana_app_name)
    provider = init_tracer_provider(resource=resource)
    app.state.tracer_provider = provider
    app.add_route('/metrics', metrics)
    app.add_middleware(PrometheusMiddleware, app_name=settings.grafana_app_name)

    AsyncioInstrumentor().instrument()
    SQLAlchemyInstrumentor().instrument(engine=create_engine().sync_engine)
    RedisInstrumentor().instrument_client(client=get_redis_client())
    HTTPX2ClientInstrumentor().instrument()
    LoggingInstrumentor().instrument(inject_trace_context=True)
    FastAPIInstrumentor.instrument_app(app=app, tracer_provider=provider)
