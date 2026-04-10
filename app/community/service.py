from app.infra_model.post_model import Post
from app.infra_repository import post_repository, comment_repository, user_repository
from app.common.enums import PostStatus
from app.common.exceptions import (
    NotFoundException, ForbiddenException, ValidationException, BadRequestException
)
from app.common.s3 import generate_thumbnail, get_presigned_url, extract_exif_from_s3
from app.common.timezone import format_datetime
from app.common.constants import POST_TITLE_MAX_LENGTH, POST_CONTENT_MAX_LENGTH


def _serialize_post(post):
    author = user_repository.find_by_id(post.user_id)
    comment_count = comment_repository.count_by_post(post.id)

    return {
        'id': post.id,
        'title': post.title,
        'content': post.content,
        'photo_url': get_presigned_url(post.photo_url) if post.photo_url else None,
        'thumbnail_url': get_presigned_url(post.thumbnail_url) if post.thumbnail_url else None,
        'allow_comments': post.allow_comments,
        'exif_data': post.exif_data,
        'status': post.status,
        'view_count': post.view_count,
        'comment_count': comment_count,
        'author': {
            'id': author.id if author else None,
            'nickname': author.nickname if author else 'Unknown',
            'profile_image_url': author.profile_image_url if author else None,
        },
        'created_at': format_datetime(post.created_at),
        'updated_at': format_datetime(post.updated_at),
    }


def create_post(user_id, title, content=None, allow_comments=True, s3_key=None):
    if not title or len(title.strip()) == 0:
        raise ValidationException('Title is required')
    if len(title) > POST_TITLE_MAX_LENGTH:
        raise ValidationException(f'Title must be at most {POST_TITLE_MAX_LENGTH} characters')
    if content and len(content) > POST_CONTENT_MAX_LENGTH:
        raise ValidationException(f'Content must be at most {POST_CONTENT_MAX_LENGTH} characters')
    if not s3_key:
        raise BadRequestException('s3_key is required')

    # Generate thumbnail from the uploaded S3 object
    thumbnail_key = None
    exif_data = None
    try:
        thumbnail_key = generate_thumbnail(s3_key)
    except Exception:
        thumbnail_key = s3_key  # fallback to original

    try:
        exif_data = extract_exif_from_s3(s3_key)
    except Exception:
        pass

    post = Post(
        user_id=user_id,
        title=title.strip(),
        content=content.strip() if content else None,
        photo_url=s3_key,
        thumbnail_url=thumbnail_key,
        allow_comments=allow_comments,
        exif_data=exif_data,
        status=PostStatus.ACTIVE.value,
    )
    post = post_repository.create(post)
    return _serialize_post(post)


def get_post(post_id):
    post = post_repository.find_active_by_id(post_id)
    if not post:
        raise NotFoundException('Post not found')

    post_repository.increment_view_count(post_id)
    post = post_repository.find_active_by_id(post_id)
    return _serialize_post(post)


def list_posts(page=1, per_page=20):
    pagination = post_repository.list_active(page=page, per_page=per_page)
    items = [_serialize_post(post) for post in pagination.items]
    return {
        'items': items,
        'total': pagination.total,
        'page': pagination.page,
        'per_page': pagination.per_page,
        'pages': pagination.pages,
    }


def list_user_posts(user_id, page=1, per_page=20):
    pagination = post_repository.list_by_user(user_id, page=page, per_page=per_page)
    items = [_serialize_post(post) for post in pagination.items]
    return {
        'items': items,
        'total': pagination.total,
        'page': pagination.page,
        'per_page': pagination.per_page,
        'pages': pagination.pages,
    }


def update_post(post_id, user_id, title=None, content=None, allow_comments=None):
    post = post_repository.find_active_by_id(post_id)
    if not post:
        raise NotFoundException('Post not found')

    if post.user_id != user_id:
        raise ForbiddenException('You can only edit your own posts')

    if title is not None:
        if len(title.strip()) == 0:
            raise ValidationException('Title cannot be empty')
        if len(title) > POST_TITLE_MAX_LENGTH:
            raise ValidationException(f'Title must be at most {POST_TITLE_MAX_LENGTH} characters')
        post.title = title.strip()

    if content is not None:
        if len(content) > POST_CONTENT_MAX_LENGTH:
            raise ValidationException(f'Content must be at most {POST_CONTENT_MAX_LENGTH} characters')
        post.content = content.strip()

    if allow_comments is not None:
        post.allow_comments = allow_comments

    post_repository.update(post)
    return _serialize_post(post)


def delete_post(post_id, user_id):
    post = post_repository.find_active_by_id(post_id)
    if not post:
        raise NotFoundException('Post not found')

    if post.user_id != user_id:
        raise ForbiddenException('You can only delete your own posts')

    post.status = PostStatus.DELETED.value
    post_repository.update(post)
    return {'message': 'Post deleted successfully'}
