from app.extensions import bcrypt
from app.infra_repository import user_repository
from app.common.encryption import decrypt_value
from app.common.enums import AuthProvider, UserStatus
from app.common.exceptions import (
    NotFoundException, BadRequestException, UnauthorizedException, ConflictException, ValidationException
)
from app.common.utils import mask_email
from app.common.timezone import format_datetime
from app.common.constants import PASSWORD_MIN_LENGTH, NICKNAME_MIN_LENGTH, NICKNAME_MAX_LENGTH


def check_nickname(nickname):
    existing = user_repository.find_by_nickname(nickname)
    if existing:
        return {'available': False, 'message': 'Nickname is already taken'}
    return {'available': True, 'message': 'Nickname is available'}


def get_profile(user_id):
    user = user_repository.find_by_id(user_id)
    if not user:
        raise NotFoundException('User not found')

    decrypted_email = decrypt_value(user.email)
    masked = mask_email(decrypted_email)

    return {
        'id': user.id,
        'nickname': user.nickname,
        'email': masked,
        'role': user.role,
        'status': user.status,
        'auth_provider': user.auth_provider,
        'profile_image_url': user.profile_image_url,
        'created_at': format_datetime(user.created_at),
    }


def update_profile(user_id, nickname=None, profile_image_url=None):
    user = user_repository.find_by_id(user_id)
    if not user:
        raise NotFoundException('User not found')

    if nickname is not None:
        if len(nickname) < NICKNAME_MIN_LENGTH:
            raise ValidationException(f'Nickname must be at least {NICKNAME_MIN_LENGTH} characters')
        if len(nickname) > NICKNAME_MAX_LENGTH:
            raise ValidationException(f'Nickname must be at most {NICKNAME_MAX_LENGTH} characters')

        existing = user_repository.find_by_nickname(nickname)
        if existing and existing.id != user_id:
            raise ConflictException('Nickname already taken')
        user.nickname = nickname

    if profile_image_url is not None:
        user.profile_image_url = profile_image_url

    user_repository.update(user)

    decrypted_email = decrypt_value(user.email)
    masked = mask_email(decrypted_email)

    return {
        'id': user.id,
        'nickname': user.nickname,
        'email': masked,
        'role': user.role,
        'status': user.status,
        'auth_provider': user.auth_provider,
        'profile_image_url': user.profile_image_url,
        'created_at': format_datetime(user.created_at),
    }


def change_password(user_id, current_password, new_password):
    user = user_repository.find_by_id(user_id)
    if not user:
        raise NotFoundException('User not found')

    if user.auth_provider != AuthProvider.LOCAL.value:
        raise BadRequestException('Cannot change password for OAuth accounts')

    if not user.password_hash or not bcrypt.check_password_hash(user.password_hash, current_password):
        raise UnauthorizedException('Current password is incorrect')

    if not new_password or len(new_password) < PASSWORD_MIN_LENGTH:
        raise ValidationException(f'New password must be at least {PASSWORD_MIN_LENGTH} characters')

    user.password_hash = bcrypt.generate_password_hash(new_password).decode('utf-8')
    user_repository.update(user)

    return {'message': 'Password changed successfully'}


def withdraw(user_id, password=None):
    user = user_repository.find_by_id(user_id)
    if not user:
        raise NotFoundException('User not found')

    if user.auth_provider == AuthProvider.LOCAL.value:
        if not password:
            raise BadRequestException('Password is required to withdraw')
        if not bcrypt.check_password_hash(user.password_hash, password):
            raise UnauthorizedException('Password is incorrect')

    user.status = UserStatus.WITHDRAWN.value
    user_repository.update(user)

    return {'message': 'Account withdrawn successfully'}
