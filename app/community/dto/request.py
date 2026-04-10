from flask_restx import Namespace, fields as restx_fields

ns = Namespace('posts', description='Community post operations')

create_post_request = ns.model('CreatePostRequest', {
    'title': restx_fields.String(required=True, description='Post title'),
    'content': restx_fields.String(required=False, description='Post content'),
    'allow_comments': restx_fields.Boolean(required=False, description='Allow comments', default=True),
})

update_post_request = ns.model('UpdatePostRequest', {
    'title': restx_fields.String(required=False, description='Post title'),
    'content': restx_fields.String(required=False, description='Post content'),
    'allow_comments': restx_fields.Boolean(required=False, description='Allow comments'),
})
