from flask_restx import Namespace, fields as restx_fields

ns = Namespace('posts', description='Community post operations')

author_info = ns.model('AuthorInfo', {
    'id': restx_fields.Integer(description='Author ID'),
    'nickname': restx_fields.String(description='Author nickname'),
    'profile_image_url': restx_fields.String(description='Author profile image URL'),
})

post_response = ns.model('PostResponse', {
    'id': restx_fields.Integer(description='Post ID'),
    'title': restx_fields.String(description='Post title'),
    'content': restx_fields.String(description='Post content'),
    'photo_url': restx_fields.String(description='Photo URL'),
    'thumbnail_url': restx_fields.String(description='Thumbnail URL'),
    'allow_comments': restx_fields.Boolean(description='Allow comments'),
    'exif_data': restx_fields.Raw(description='EXIF data'),
    'status': restx_fields.String(description='Post status'),
    'view_count': restx_fields.Integer(description='View count'),
    'comment_count': restx_fields.Integer(description='Comment count'),
    'author': restx_fields.Nested(author_info),
    'created_at': restx_fields.String(description='Created at'),
    'updated_at': restx_fields.String(description='Updated at'),
})

post_list_response = ns.model('PostListResponse', {
    'items': restx_fields.List(restx_fields.Nested(post_response)),
    'total': restx_fields.Integer(description='Total items'),
    'page': restx_fields.Integer(description='Current page'),
    'per_page': restx_fields.Integer(description='Items per page'),
    'pages': restx_fields.Integer(description='Total pages'),
})

message_response = ns.model('PostMessageResponse', {
    'message': restx_fields.String(description='Response message'),
})
