from flask_restx import Namespace, fields as restx_fields

ns = Namespace('comments', description='Comment operations')

comment_author_info = ns.model('CommentAuthorInfo', {
    'id': restx_fields.Integer(description='Author ID'),
    'nickname': restx_fields.String(description='Author nickname'),
    'profile_image_url': restx_fields.String(description='Author profile image URL'),
})

comment_response = ns.model('CommentResponse', {
    'id': restx_fields.Integer(description='Comment ID'),
    'post_id': restx_fields.Integer(description='Post ID'),
    'content': restx_fields.String(description='Comment content'),
    'status': restx_fields.String(description='Comment status'),
    'author': restx_fields.Nested(comment_author_info),
    'created_at': restx_fields.String(description='Created at'),
    'updated_at': restx_fields.String(description='Updated at'),
})

comment_list_response = ns.model('CommentListResponse', {
    'items': restx_fields.List(restx_fields.Nested(comment_response)),
    'total': restx_fields.Integer(description='Total items'),
    'page': restx_fields.Integer(description='Current page'),
    'per_page': restx_fields.Integer(description='Items per page'),
    'pages': restx_fields.Integer(description='Total pages'),
})

message_response = ns.model('CommentMessageResponse', {
    'message': restx_fields.String(description='Response message'),
})
