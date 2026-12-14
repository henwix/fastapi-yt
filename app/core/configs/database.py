from pydantic_settings import BaseSettings


class DatabaseSettings(BaseSettings):
    db_user: str = 'postgres'
    db_password: str = 'postgres'
    db_name: str = 'postgres'
    db_host: str = 'postgres'
    db_port: int = 5432
    db_echo: bool = False

    db_pool_size: int = 50
    db_max_overflow: int = 10
    db_pool_pre_ping: bool = True

    redis_host: str = 'redis'
    redis_port: int = 6379

    @property
    def db_url(self) -> str:
        return f'postgresql+asyncpg://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}'

    @property
    def redis_url(self) -> str:
        return f'redis://{self.redis_host}:{self.redis_port}'
