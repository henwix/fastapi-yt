from contextlib import asynccontextmanager

from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.configs import settings
from app.infrastructure.di.container import get_container
from app.infrastructure.logging.config import configure_logging
from app.infrastructure.observability.otel import init_otel
from app.infrastructure.observability.prometheus import PrometheusMiddleware, metrics
from app.infrastructure.taskiq.broker import get_broker
from app.presentation.api.exceptions.exception_handler import ExceptionHandler
from app.presentation.api.middlewares import request_id_middleware
from app.presentation.api.v1.handlers import v1_router


def setup_di(app: FastAPI) -> None:
    container = get_container()
    setup_dishka(container=container, app=app)


def setup_routers(app: FastAPI) -> None:
    app.include_router(router=v1_router, prefix='/v1')
    app.add_route('/metrics', metrics)


def setup_middlewares(app: FastAPI) -> None:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_allowed_origins,
        allow_credentials=True,
        allow_methods=['*'],
        allow_headers=['*'],
        expose_headers=settings.cors_exposed_headers,
    )
    app.add_middleware(BaseHTTPMiddleware, dispatch=request_id_middleware)
    app.add_middleware(PrometheusMiddleware, app_name='fastapi-yt')


def setup_exception_handler(app: FastAPI) -> None:
    exception_handler = ExceptionHandler()
    exception_handler.setup_handler(app=app)


@asynccontextmanager
async def lifespan(app: FastAPI):
    broker = get_broker()
    if not broker.is_worker_process:
        await broker.startup()

    yield

    if not broker.is_worker_process:
        await broker.shutdown()
    await app.state.dishka_container.close()

    if settings.grafana_enable:
        app.state.tracer_provider.shutdown()


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        lifespan=lifespan,
    )

    setup_di(app=app)
    setup_routers(app=app)
    setup_middlewares(app=app)
    setup_exception_handler(app=app)

    if settings.grafana_enable:
        init_otel(app=app)

    configure_logging()
    return app
