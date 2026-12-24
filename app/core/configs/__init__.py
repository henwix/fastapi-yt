from pathlib import Path

from pydantic_settings import SettingsConfigDict

from app.core.configs.auth import AuthSettings
from app.core.configs.cleanups import CleanupsSettings
from app.core.configs.database import DatabaseSettings
from app.core.configs.email import EmailSettings
from app.core.configs.general import GeneralSettings
from app.core.configs.http import HttpSettings
from app.core.configs.oauth import OAuthSettings
from app.core.configs.observability import ObservabilitySettings
from app.core.configs.s3 import S3Settings

BASE_DIR = Path(__name__).resolve().parent


class Settings(
    GeneralSettings,
    HttpSettings,
    DatabaseSettings,
    AuthSettings,
    OAuthSettings,
    S3Settings,
    EmailSettings,
    CleanupsSettings,
    ObservabilitySettings,
):
    model_config = SettingsConfigDict(
        extra='ignore',
        env_file=BASE_DIR / '.env',
    )


settings = Settings()
