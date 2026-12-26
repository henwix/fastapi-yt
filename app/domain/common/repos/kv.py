from abc import ABC, abstractmethod


class IKVRepo(ABC):
    @abstractmethod
    async def set(self, key: str, value: str | bytes | int | float, ttl_seconds: int) -> None: ...

    @abstractmethod
    async def get(self, key: str) -> str | None: ...

    @abstractmethod
    async def getdel(self, key: str) -> str | None: ...

    @abstractmethod
    async def get_keys_by_pattern(self, pattern: str, count: int = 10) -> list[str]: ...

    @abstractmethod
    async def delete(self, key: str) -> bool: ...

    @abstractmethod
    async def delete_with_lock(self, key: str) -> bool: ...
