from sqlalchemy import RowMapping

from app.application.subscriptions.dto import DetailedSubscription
from app.utils.builders import build_public_bucket_url


def convert_row_to_detailed_subscription_dto(row: RowMapping) -> DetailedSubscription:
    return DetailedSubscription(
        subscription_id=row.id,
        channel_slug=row.slug,
        created_at=row.created_at,
        channel_avatar_url=build_public_bucket_url(key=row.channel_avatar_key),
    )
