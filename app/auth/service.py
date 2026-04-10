import jwt
from datetime import datetime, timezone, timedelta
from flask import current_app
from google.oauth2 import id_token as google_id_token
from google.auth.transport import requests as google_requests

from app.extensions import bcrypt
from app.infra_model.user_model import User
from app.infra_repository import user_repository
from app.common.encryption import encrypt_value, decrypt_value, hash_value
from app.common.enums import AuthProvider, UserRole, UserStatus
from app.common.exceptions import (
    BadRequestException, ConflictException, UnauthorizedException, NotFoundException, ValidationException
)
from app.common.timezone import utc_now
from app.common.constants import PASSWORD_MIN_LENGTH, NICKNAME_MIN_LENGTH, NICKNAME_MAX_LENGTH


def _generate_token(user):
    payload = {
        'user_id': user.id,
        'role': user.role,
        'iat': datetime.now(timezone.utc),
        'exp': datetime.now(timezone.utc) + timedelta(hours=current_app.config.get('JWT_EXPIRY_HOURS', 24)),
    }
    token = jwt.encode(payload, current_app.config['JWT_SECRET_KEY'], algorithm='HS256')
    return token


def _validate_password(password):
    if not password or len(password) < PASSWORD_MIN_LENGTH:
        raise ValidationException(f'Password must be at least {PASSWORD_MIN_LENGTH} characters')


def _validate_nickname(nickname):
    if not nickname or len(nickname) < NICKNAME_MIN_LENGTH:
        raise ValidationException(f'Nickname must be at least {NICKNAME_MIN_LENGTH} characters')
    if len(nickname) > NICKNAME_MAX_LENGTH:
        raise ValidationException(f'Nickname must be at most {NICKNAME_MAX_LENGTH} characters')


def signup(email, password, nickname, terms_agreed):
    if not terms_agreed:
        raise BadRequestException('You must agree to the terms of service')

    if not email or '@' not in email:
        raise ValidationException('Invalid email format')

    _validate_password(password)
    _validate_nickname(nickname)

    existing = user_repository.find_by_nickname(nickname)
    if existing:
        raise ConflictException('Nickname already taken')

    email_hash = hash_value(email)
    encrypted_email = encrypt_value(email)

    existing = user_repository.find_by_email_hash(email_hash)
    if existing:
        raise ConflictException('Email already registered')

    password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

    user = User(
        email=encrypted_email,
        email_hash=email_hash,
        nickname=nickname,
        password_hash=password_hash,
        auth_provider=AuthProvider.LOCAL.value,
        role=UserRole.USER.value,
        status=UserStatus.ACTIVE.value,
        terms_agreed_at=utc_now(),
    )
    user = user_repository.create(user)
    token = _generate_token(user)

    return {
        'message': 'Signup successful',
        'token': token,
        'user_id': user.id,
        'nickname': user.nickname,
        'role': user.role,
    }


def login(email, password):
    if not email or not password:
        raise BadRequestException('Email and password are required')

    email_hash = hash_value(email)
    user = user_repository.find_by_email_hash(email_hash)

    if not user:
        raise UnauthorizedException('Invalid email or password')

    if user.status == UserStatus.BANNED.value:
        raise UnauthorizedException('Your account has been banned')

    if user.status == UserStatus.WITHDRAWN.value:
        raise UnauthorizedException('This account has been withdrawn')

    if user.auth_provider != AuthProvider.LOCAL.value:
        raise BadRequestException('Please use Google login for this account')

    if not user.password_hash or not bcrypt.check_password_hash(user.password_hash, password):
        raise UnauthorizedException('Invalid email or password')

    token = _generate_token(user)

    return {
        'message': 'Login successful',
        'token': token,
        'user_id': user.id,
        'nickname': user.nickname,
        'role': user.role,
    }


def google_auth(token_str, nickname=None):
    try:
        idinfo = google_id_token.verify_oauth2_token(
            token_str,
            google_requests.Request(),
            current_app.config['GOOGLE_CLIENT_ID']
        )
    except Exception:
        raise UnauthorizedException('Invalid Google ID token')

    google_email = idinfo.get('email')
    if not google_email:
        raise BadRequestException('Google account has no email')

    email_hash = hash_value(google_email)
    encrypted_email = encrypt_value(google_email)
    user = user_repository.find_by_email_hash(email_hash)

    if user:
        if user.status == UserStatus.BANNED.value:
            raise UnauthorizedException('Your account has been banned')
        if user.status == UserStatus.WITHDRAWN.value:
            raise UnauthorizedException('This account has been withdrawn')

        token = _generate_token(user)
        return {
            'message': 'Google login successful',
            'token': token,
            'user_id': user.id,
            'nickname': user.nickname,
            'role': user.role,
        }

    if not nickname:
        nickname = google_email.split('@')[0]

    existing = user_repository.find_by_nickname(nickname)
    if existing:
        nickname = f"{nickname}_{user_repository.count_all() + 1}"

    profile_image = idinfo.get('picture')

    user = User(
        email=encrypted_email,
        email_hash=email_hash,
        nickname=nickname,
        password_hash=None,
        auth_provider=AuthProvider.GOOGLE.value,
        role=UserRole.USER.value,
        status=UserStatus.ACTIVE.value,
        profile_image_url=profile_image,
        terms_agreed_at=utc_now(),
    )
    user = user_repository.create(user)
    token = _generate_token(user)

    return {
        'message': 'Google signup successful',
        'token': token,
        'user_id': user.id,
        'nickname': user.nickname,
        'role': user.role,
    }


def password_reset(email, new_password):
    if not email:
        raise BadRequestException('Email is required')

    _validate_password(new_password)

    email_hash = hash_value(email)
    user = user_repository.find_by_email_hash(email_hash)

    if not user:
        raise NotFoundException('User not found')

    if user.auth_provider != AuthProvider.LOCAL.value:
        raise BadRequestException('Cannot reset password for OAuth accounts')

    user.password_hash = bcrypt.generate_password_hash(new_password).decode('utf-8')
    user_repository.update(user)

    return {'message': 'Password reset successful'}
