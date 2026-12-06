from fastapi import FastAPI
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

from app.core.configs import settings


def init_resource(service_name: str) -> Resource:
    return Resource.create(
        {
            'service.name': service_name,
        }
    )


def init_tracer(resource: Resource) -> TracerProvider:
    provider = TracerProvider(resource=resource)
    exporter = OTLPSpanExporter(endpoint=settings.grafana_otlp_grpc_endpoint, insecure=True)
    processor = BatchSpanProcessor(span_exporter=exporter)

    provider.add_span_processor(processor)
    trace.set_tracer_provider(provider)
    return provider


def init_otel(app: FastAPI) -> None:
    resource = init_resource(service_name='fastapi-yt')
    tracer = init_tracer(resource=resource)
    app.state.tracer_provider = tracer
    FastAPIInstrumentor.instrument_app(app=app, tracer_provider=tracer)
