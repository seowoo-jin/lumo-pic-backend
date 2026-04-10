from app.infra_model.comment_model import Comment
from app.infra_repository import comment_repository, post_repository, user_repository
from app.common.enums import CommentStatus, PostStatus
from app.common.exceptions import (
    NotFoundException, ForbiddenException, ValidationException, BadRequestException
)
from app.common.timezone import format_datetime
from app.common.constants import COMMENT_MAX_LENGTH


def _serialize_comment(comment):
    author = user_repository.find_by_id(comment.user_id)
    return {
        'id': comment.id,
        'post_id': comment.post_id,
        'content': comment.content,
        'status': comment.status,
        'author': {
            'id': author.id if author else None,
            'nickname': author.nickname if author else 'Unknown',
            'profile_image_url': author.profile_image_url if author else None,
        },
        'created_at': format_datetime(comment.created_at),
        'updated_at': format_datetime(comment.updated_at),
    }


def create_comment(post_id, user_id, content):
    post = post_repository.find_active_by_id(post_id)
    if not post:
        raise NotFoundException('Post not found')

    if not post.allow_comments:
        raise BadRequestException('Comments are disabled for this post')

    if not content or len(content.strip()) == 0:
        raise ValidationException('Comment content is required')
    if len(content) > COMMENT_MAX_LENGTH:
        raise ValidationException(f'Comment must be at most {COMMENT_MAX_LENGTH} characters')

    comment = Comment(
        post_id=post_id,
        user_id=user_id,
        content=content.strip(),
        status=CommentStatus.ACTIVE.value,
    )
    comment = comment_repository.create(comment)
    return _serialize_comment(comment)


def list_comments(post_id, page=1, per_page=20):
    post = post_repository.find_active_by_id(post_id)
    if not post:
        raise NotFoundException('Post not found')

    pagination = comment_repository.list_by_post(post_id, page=page, per_page=per_page)
    items = [_serialize_comment(c) for c in pagination.items]

    return {
        'items': items,
        'total': pagination.total,
        'page': pagination.page,
        'per_page': pagination.per_page,
        'pages': pagination.pages,
    }


def update_comment(comment_id, user_id, content):
    comment = comment_repository.find_by_id(comment_id)
    if not comment:
        raise NotFoundException('Comment not found')

    if comment.status != CommentStatus.ACTIVE.value:
        raise NotFoundException('Comment not found')

    if comment.user_id != user_id:
        raise ForbiddenException('You can only edit your own comments')

    if not content or len(content.strip()) == 0:
        raise ValidationException('Comment content is required')
    if len(content) > COMMENT_MAX_LENGTH:
        raise ValidationException(f'Comment must be at most {COMMENT_MAX_LENGTH} characters')

    comment.content = content.strip()
    comment_repository.update(comment)
    return _serialize_comment(comment)


def delete_comment(comment_id, user_id):
    comment = comment_repository.find_by_id(comment_id)
    if not comment:
        raise NotFoundException('Comment not found')

    if comment.status != CommentStatus.ACTIVE.value:
        raise NotFoundException('Comment not found')

    if comment.user_id != user_id:
        raise ForbiddenException('You can only delete your own comments')

    comment.status = CommentStatus.DELETED.value
    comment_repository.update(comment)
    return {'message': 'Comment deleted successfully'}
