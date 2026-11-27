from sqlalchemy import RowMapping

from app.application.videos.dto import DetailedVideoComment
from app.utils.builders import build_public_bucket_url


def convert_row_to_detailed_video_comment_dto(row: RowMapping) -> DetailedVideoComment:
    return DetailedVideoComment(
        id=row.id,
        text=row.text,
        reply_level=row.reply_level,
        is_edited=row.is_edited,
        reply_comment_id=row.reply_comment_id,
        created_at=row.created_at,
        channel_slug=row.channel_slug,
        channel_avatar_url=build_public_bucket_url(key=row.channel_avatar_key),
    )
