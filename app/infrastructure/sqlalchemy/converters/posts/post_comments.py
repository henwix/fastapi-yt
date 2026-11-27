from sqlalchemy import RowMapping

from app.application.posts.dto import DetailedPostComment
from app.utils.builders import build_public_bucket_url


def convert_row_to_detailed_post_comment_dto(row: RowMapping) -> DetailedPostComment:
    return DetailedPostComment(
        id=row.id,
        text=row.text,
        reply_level=row.reply_level,
        is_edited=row.is_edited,
        reply_comment_id=row.reply_comment_id,
        created_at=row.created_at,
        channel_slug=row.channel_slug,
        channel_avatar_url=build_public_bucket_url(key=row.channel_avatar_key),
    )
