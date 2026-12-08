from functools import lru_cache
from typing import Literal

import msgspec
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from app.core.configs import settings


@lru_cache(1)
def create_engine(
    db_url: str = settings.db_url,
    echo: bool = settings.db_echo,
    echo_pool: bool | Literal['debug'] = settings.db_echo,
) -> AsyncEngine:
    return create_async_engine(
        url=db_url,
        echo=echo,
        echo_pool=echo_pool,
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        pool_pre_ping=settings.db_pool_pre_ping,
        json_serializer=lambda data: msgspec.json.encode(data).decode(),
        json_deserializer=msgspec.json.decode,
    )


def create_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(bind=engine, expire_on_commit=False)
