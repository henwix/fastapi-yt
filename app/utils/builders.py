from app.core.configs import settings


def build_public_bucket_url(key: str | None) -> str | None:
    return f'{settings.s3_public_bucket_url}/{key}' if key else None
