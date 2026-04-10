from flask_restx import fields

comment_id_field = {'id': fields.Integer(description='Comment ID')}
content_field = {'content': fields.String(description='Comment content')}
status_field = {'status': fields.String(description='Comment status')}
created_at_field = {'created_at': fields.String(description='Created at')}
updated_at_field = {'updated_at': fields.String(description='Updated at')}
