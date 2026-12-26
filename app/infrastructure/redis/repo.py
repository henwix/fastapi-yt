from dataclasses import dataclass
from typing import cast

from redis.asyncio import Redis
from redis.asyncio.lock import Lock

from app.domain.common.repos.kv import IKVRepo


@dataclass
class RedisRepo(IKVRepo):
    _redis: Redis

    async def set(self, key: str, value: str | bytes | int | float, ttl_seconds: int) -> None:
        await self._redis.set(name=key, value=value, ex=ttl_seconds)

    async def get(self, key: str) -> str | None:
        return cast(str | None, await self._redis.get(name=key))  # typing.cast is used because decode_responses = True

    async def getdel(self, key: str) -> str | None:
        return cast(
            str | None, await self._redis.getdel(name=key)
        )  # typing.cast is used because decode_responses = True

    async def get_keys_by_pattern(self, pattern: str, count: int = 10) -> list[str]:
        return [match async for match in self._redis.scan_iter(match=pattern, count=count)]

    async def delete(self, key: str) -> bool:
        return (await self._redis.delete(key)) > 0

    async def delete_with_lock(self, key: str) -> bool:
        async with Lock(redis=self._redis, name=f'lock:{key}', timeout=15, blocking_timeout=15):
            return (await self._redis.delete(key)) > 0
