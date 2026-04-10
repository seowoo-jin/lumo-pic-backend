from flask import request, g
from flask_restx import Namespace, Resource, fields as restx_fields
from app.comment import service as comment_service
from app.common.decorators import jwt_required
from app.common.exceptions import AppException

ns = Namespace('comments', description='Comment operations')

# Request models
create_comment_model = ns.model('CreateCommentRequest', {
    'content': restx_fields.String(required=True, description='Comment content'),
})

update_comment_model = ns.model('UpdateCommentRequest', {
    'content': restx_fields.String(required=True, description='Updated comment content'),
})

# Response models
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


@ns.route('/<int:post_id>/comments')
class CommentList(Resource):
    @ns.marshal_with(comment_list_response)
    @ns.doc(description='List comments for a post', params={
        'page': 'Page number',
        'per_page': 'Items per page',
    })
    def get(self, post_id):
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        result = comment_service.list_comments(post_id=post_id, page=page, per_page=per_page)
        return result, 200

    @ns.expect(create_comment_model)
    @ns.marshal_with(comment_response, code=201)
    @ns.doc(description='Create a comment on a post', security='Bearer')
    @jwt_required
    def post(self, post_id):
        user_id = g.current_user['user_id']
        data = request.get_json()
        result = comment_service.create_comment(
            post_id=post_id,
            user_id=user_id,
            content=data.get('content'),
        )
        return result, 201


@ns.route('/<int:post_id>/comments/<int:comment_id>')
class CommentDetail(Resource):
    @ns.expect(update_comment_model)
    @ns.marshal_with(comment_response)
    @ns.doc(description='Update a comment', security='Bearer')
    @jwt_required
    def put(self, post_id, comment_id):
        user_id = g.current_user['user_id']
        data = request.get_json()
        result = comment_service.update_comment(
            comment_id=comment_id,
            user_id=user_id,
            content=data.get('content'),
        )
        return result, 200

    @ns.marshal_with(message_response)
    @ns.doc(description='Delete a comment', security='Bearer')
    @jwt_required
    def delete(self, post_id, comment_id):
        user_id = g.current_user['user_id']
        result = comment_service.delete_comment(
            comment_id=comment_id,
            user_id=user_id,
        )
        return result, 200


@ns.errorhandler(AppException)
def handle_app_exception(error):
    return {'message': error.message}, error.status_code
