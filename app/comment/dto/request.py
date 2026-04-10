from flask_restx import Namespace, fields as restx_fields

ns = Namespace('comments', description='Comment operations')

create_comment_request = ns.model('CreateCommentRequest', {
    'content': restx_fields.String(required=True, description='Comment content'),
})

update_comment_request = ns.model('UpdateCommentRequest', {
    'content': restx_fields.String(required=True, description='Updated comment content'),
})
