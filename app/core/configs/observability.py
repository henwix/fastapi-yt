from pydantic_settings import BaseSettings


class ObservabilitySettings(BaseSettings):
    grafana_otlp_grpc_endpoint: str = 'alloy:4317'
    grafana_app_name: str = 'backend'
    grafana_enable: bool = True

    trace_id_request_header: str = 'X-Request-ID'
    trace_default_value: str = '0'
