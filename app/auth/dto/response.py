from flask_restx import Namespace, fields as restx_fields

ns = Namespace('auth', description='Authentication operations')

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
