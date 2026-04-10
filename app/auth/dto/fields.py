from flask_restx import fields

email_field = {'email': fields.String(required=True, description='User email', example='user@example.com')}
password_field = {'password': fields.String(required=True, description='User password', example='MyP@ssw0rd')}
nickname_field = {'nickname': fields.String(required=True, description='User nickname', example='photographer01')}
terms_agreed_field = {'terms_agreed': fields.Boolean(required=True, description='Terms agreement', example=True)}
google_id_token_field = {'id_token': fields.String(required=True, description='Google ID token')}
new_password_field = {'new_password': fields.String(required=True, description='New password', example='NewP@ssw0rd')}
token_field = {'token': fields.String(description='JWT access token')}
user_id_field = {'user_id': fields.Integer(description='User ID')}
role_field = {'role': fields.String(description='User role')}
message_field = {'message': fields.String(description='Response message')}
