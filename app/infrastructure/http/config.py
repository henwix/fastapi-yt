from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import httpx2

from app.core.configs import settings


@asynccontextmanager
async def get_httpx2_client() -> AsyncGenerator[httpx2.AsyncClient]:
    timeout = httpx2.Timeout(timeout=settings.http_default_timeout)

    limits = httpx2.Limits(
        max_connections=settings.http_max_connections,
        max_keepalive_connections=settings.http_max_keepalive_connections,
        keepalive_expiry=settings.http_keepalive_expiry,
    )

    async with httpx2.AsyncClient(timeout=timeout, limits=limits) as client:
        yield client
