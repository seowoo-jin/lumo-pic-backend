from flask_restx import Namespace, fields as restx_fields

ns = Namespace('users', description='User operations')

user_profile_response = ns.model('UserProfileResponse', {
    'id': restx_fields.Integer(description='User ID'),
    'nickname': restx_fields.String(description='User nickname'),
    'email': restx_fields.String(description='User email (masked)'),
    'role': restx_fields.String(description='User role'),
    'status': restx_fields.String(description='User status'),
    'auth_provider': restx_fields.String(description='Auth provider'),
    'profile_image_url': restx_fields.String(description='Profile image URL'),
    'created_at': restx_fields.String(description='Created at'),
})

message_response = ns.model('UserMessageResponse', {
    'message': restx_fields.String(description='Response message'),
})
