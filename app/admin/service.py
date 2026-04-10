from app.infra_model.admin_log_model import AdminLog
from app.infra_repository import user_repository, post_repository, admin_repository
from app.common.encryption import decrypt_value
from app.common.enums import AdminAction, UserStatus, PostStatus
from app.common.exceptions import NotFoundException, BadRequestException
from app.common.utils import mask_email
from app.common.timezone import format_datetime


def get_dashboard():
    total_users = user_repository.count_all()
    total_posts = post_repository.count_all()
    weekly_active_users = admin_repository.count_weekly_active_users()
    active_users = user_repository.count_by_status(UserStatus.ACTIVE.value)
    banned_users = user_repository.count_by_status(UserStatus.BANNED.value)
    active_posts = post_repository.count_active()

    return {
        'total_users': total_users,
        'total_posts': total_posts,
        'weekly_active_users': weekly_active_users,
        'active_users': active_users,
        'banned_users': banned_users,
        'active_posts': active_posts,
    }


def search_users(keyword=None, page=1, per_page=20):
    pagination = user_repository.search_users(keyword=keyword, page=page, per_page=per_page)
    items = []
    for user in pagination.items:
        decrypted_email = decrypt_value(user.email)
        items.append({
            'id': user.id,
            'nickname': user.nickname,
            'email_masked': mask_email(decrypted_email),
            'role': user.role,
            'status': user.status,
            'auth_provider': user.auth_provider,
            'created_at': format_datetime(user.created_at),
        })

    return {
        'items': items,
        'total': pagination.total,
        'page': pagination.page,
        'per_page': pagination.per_page,
        'pages': pagination.pages,
    }


def search_posts(keyword=None, page=1, per_page=20):
    pagination = post_repository.search_posts(keyword=keyword, page=page, per_page=per_page)
    items = []
    for post in pagination.items:
        author = user_repository.find_by_id(post.user_id)
        items.append({
            'id': post.id,
            'title': post.title,
            'content': post.content,
            'photo_url': post.photo_url,
            'thumbnail_url': post.thumbnail_url,
            'status': post.status,
            'view_count': post.view_count,
            'author': {
                'id': author.id if author else None,
                'nickname': author.nickname if author else 'Unknown',
                'profile_image_url': author.profile_image_url if author else None,
            },
            'created_at': format_datetime(post.created_at),
            'updated_at': format_datetime(post.updated_at),
        })

    return {
        'items': items,
        'total': pagination.total,
        'page': pagination.page,
        'per_page': pagination.per_page,
        'pages': pagination.pages,
    }


def ban_user(admin_id, target_user_id, reason):
    user = user_repository.find_by_id(target_user_id)
    if not user:
        raise NotFoundException('User not found')

    if user.status == UserStatus.BANNED.value:
        raise BadRequestException('User is already banned')

    user.status = UserStatus.BANNED.value
    user_repository.update(user)

    log = AdminLog(
        admin_id=admin_id,
        action=AdminAction.BAN_USER.value,
        target_user_id=target_user_id,
        reason=reason,
    )
    admin_repository.create_log(log)

    return {'message': f'User {user.nickname} has been banned'}


def unban_user(admin_id, target_user_id, reason):
    user = user_repository.find_by_id(target_user_id)
    if not user:
        raise NotFoundException('User not found')

    if user.status != UserStatus.BANNED.value:
        raise BadRequestException('User is not banned')

    user.status = UserStatus.ACTIVE.value
    user_repository.update(user)

    log = AdminLog(
        admin_id=admin_id,
        action=AdminAction.UNBAN_USER.value,
        target_user_id=target_user_id,
        reason=reason,
    )
    admin_repository.create_log(log)

    return {'message': f'User {user.nickname} has been unbanned'}


def view_personal_info(admin_id, target_user_id, reason):
    user = user_repository.find_by_id(target_user_id)
    if not user:
        raise NotFoundException('User not found')

    log = AdminLog(
        admin_id=admin_id,
        action=AdminAction.VIEW_PERSONAL_INFO.value,
        target_user_id=target_user_id,
        reason=reason,
    )
    admin_repository.create_log(log)

    decrypted_email = decrypt_value(user.email)

    return {
        'id': user.id,
        'email': decrypted_email,
        'nickname': user.nickname,
        'auth_provider': user.auth_provider,
        'status': user.status,
        'created_at': format_datetime(user.created_at),
    }


def force_delete_post(admin_id, post_id, reason):
    post = post_repository.find_by_id(post_id)
    if not post:
        raise NotFoundException('Post not found')

    if post.status == PostStatus.FORCE_DELETED.value:
        raise BadRequestException('Post is already force deleted')

    post.status = PostStatus.FORCE_DELETED.value
    post_repository.update(post)

    log = AdminLog(
        admin_id=admin_id,
        action=AdminAction.FORCE_DELETE_POST.value,
        target_post_id=post_id,
        target_user_id=post.user_id,
        reason=reason,
    )
    admin_repository.create_log(log)

    return {'message': f'Post {post_id} has been force deleted'}
