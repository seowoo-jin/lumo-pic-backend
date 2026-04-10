from flask import request
from flask_restx import Namespace, Resource, fields as restx_fields
from app.extensions import limiter
from app.auth import service as auth_service
from app.common.exceptions import AppException

ns = Namespace('auth', description='Authentication operations')

# Request models
signup_model = ns.model('SignupRequest', {
    'email': restx_fields.String(required=True, description='User email', example='user@example.com'),
    'password': restx_fields.String(required=True, description='User password', example='MyP@ssw0rd'),
    'nickname': restx_fields.String(required=True, description='User nickname', example='photographer01'),
    'terms_agreed': restx_fields.Boolean(required=True, description='Terms agreement', example=True),
})

login_model = ns.model('LoginRequest', {
    'email': restx_fields.String(required=True, description='User email'),
    'password': restx_fields.String(required=True, description='User password'),
})

google_auth_model = ns.model('GoogleAuthRequest', {
    'id_token': restx_fields.String(required=True, description='Google ID token'),
    'nickname': restx_fields.String(required=False, description='Nickname for new Google users'),
})

password_reset_model = ns.model('PasswordResetRequest', {
    'email': restx_fields.String(required=True, description='User email'),
    'new_password': restx_fields.String(required=True, description='New password'),
})

# Response models
auth_response = ns.model('AuthResponse', {
    'message': restx_fields.String(description='Response message'),
    'token': restx_fields.String(description='JWT access token'),
    'user_id': restx_fields.Integer(description='User ID'),
    'nickname': restx_fields.String(description='User nickname'),
    'role': restx_fields.String(description='User role'),
})

message_response = ns.model('MessageResponse', {
    'message': restx_fields.String(description='Response message'),
})


@ns.route('/signup')
class Signup(Resource):
    @ns.expect(signup_model)
    @ns.marshal_with(auth_response, code=201)
    @ns.doc(description='Register a new user')
    @limiter.limit("10/minute")
    def post(self):
        data = request.get_json()
        result = auth_service.signup(
            email=data.get('email'),
            password=data.get('password'),
            nickname=data.get('nickname'),
            terms_agreed=data.get('terms_agreed', False),
        )
        return result, 201


@ns.route('/login')
class Login(Resource):
    @ns.expect(login_model)
    @ns.marshal_with(auth_response)
    @ns.doc(description='Login with email and password')
    @limiter.limit("20/minute")
    def post(self):
        data = request.get_json()
        result = auth_service.login(
            email=data.get('email'),
            password=data.get('password'),
        )
        return result, 200


@ns.route('/google')
class GoogleAuth(Resource):
    @ns.expect(google_auth_model)
    @ns.marshal_with(auth_response)
    @ns.doc(description='Authenticate with Google')
    @limiter.limit("20/minute")
    def post(self):
        data = request.get_json()
        result = auth_service.google_auth(
            token_str=data.get('id_token'),
            nickname=data.get('nickname'),
        )
        return result, 200


@ns.route('/password-reset')
class PasswordReset(Resource):
    @ns.expect(password_reset_model)
    @ns.marshal_with(message_response)
    @ns.doc(description='Reset password')
    @limiter.limit("5/minute")
    def post(self):
        data = request.get_json()
        result = auth_service.password_reset(
            email=data.get('email'),
            new_password=data.get('new_password'),
        )
        return result, 200


@ns.errorhandler(AppException)
def handle_app_exception(error):
    return {'message': error.message}, error.status_code
