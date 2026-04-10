from flask_restx import fields

post_id_field = {'id': fields.Integer(description='Post ID')}
title_field = {'title': fields.String(description='Post title')}
content_field = {'content': fields.String(description='Post content')}
photo_url_field = {'photo_url': fields.String(description='Photo URL')}
thumbnail_url_field = {'thumbnail_url': fields.String(description='Thumbnail URL')}
allow_comments_field = {'allow_comments': fields.Boolean(description='Allow comments')}
exif_data_field = {'exif_data': fields.Raw(description='EXIF data')}
status_field = {'status': fields.String(description='Post status')}
view_count_field = {'view_count': fields.Integer(description='View count')}
created_at_field = {'created_at': fields.String(description='Created at')}
updated_at_field = {'updated_at': fields.String(description='Updated at')}
