from pydantic_settings import BaseSettings


class GrafanaSettings(BaseSettings):
    grafana_otlp_grpc_endpoint: str
    grafana_enable: bool
