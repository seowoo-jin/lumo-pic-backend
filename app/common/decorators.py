import functools
import jwt
from flask import request, g, current_app
from app.common.exceptions import UnauthorizedException, ForbiddenException
from app.common.enums import UserRole


def jwt_required(f):
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            raise UnauthorizedException('Missing or invalid Authorization header')

        token = auth_header[7:]
        try:
            payload = jwt.decode(
                token,
                current_app.config['JWT_SECRET_KEY'],
                algorithms=['HS256']
            )
        except jwt.ExpiredSignatureError:
            raise UnauthorizedException('Token has expired')
        except jwt.InvalidTokenError:
            raise UnauthorizedException('Invalid token')

        g.current_user = {
            'user_id': payload['user_id'],
            'role': payload['role'],
        }
        return f(*args, **kwargs)

    return decorated


def admin_required(f):
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            raise UnauthorizedException('Missing or invalid Authorization header')

        token = auth_header[7:]
        try:
            payload = jwt.decode(
                token,
                current_app.config['JWT_SECRET_KEY'],
                algorithms=['HS256']
            )
        except jwt.ExpiredSignatureError:
            raise UnauthorizedException('Token has expired')
        except jwt.InvalidTokenError:
            raise UnauthorizedException('Invalid token')

        if payload.get('role') != UserRole.ADMIN.value:
            raise ForbiddenException('Admin access required')

        g.current_user = {
            'user_id': payload['user_id'],
            'role': payload['role'],
        }
        return f(*args, **kwargs)

    return decorated
