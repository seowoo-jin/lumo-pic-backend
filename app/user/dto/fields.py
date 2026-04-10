from flask_restx import fields

user_id_field = {'id': fields.Integer(description='User ID')}
nickname_field = {'nickname': fields.String(description='User nickname')}
email_field = {'email': fields.String(description='User email (masked)')}
role_field = {'role': fields.String(description='User role')}
status_field = {'status': fields.String(description='User status')}
profile_image_url_field = {'profile_image_url': fields.String(description='Profile image URL')}
auth_provider_field = {'auth_provider': fields.String(description='Auth provider')}
created_at_field = {'created_at': fields.String(description='Created at')}
updated_at_field = {'updated_at': fields.String(description='Updated at')}
