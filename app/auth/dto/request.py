from flask_restx import Namespace, fields as restx_fields

ns = Namespace('auth', description='Authentication operations')

signup_request = ns.model('SignupRequest', {
    'email': restx_fields.String(required=True, description='User email', example='user@example.com'),
    'password': restx_fields.String(required=True, description='User password', example='MyP@ssw0rd'),
    'nickname': restx_fields.String(required=True, description='User nickname', example='photographer01'),
    'terms_agreed': restx_fields.Boolean(required=True, description='Terms agreement', example=True),
})

login_request = ns.model('LoginRequest', {
    'email': restx_fields.String(required=True, description='User email'),
    'password': restx_fields.String(required=True, description='User password'),
})

google_auth_request = ns.model('GoogleAuthRequest', {
    'id_token': restx_fields.String(required=True, description='Google ID token'),
    'nickname': restx_fields.String(required=False, description='Nickname for new Google users'),
})

password_reset_request = ns.model('PasswordResetRequest', {
    'email': restx_fields.String(required=True, description='User email'),
    'new_password': restx_fields.String(required=True, description='New password'),
})
