from flask import request, g
from flask_restx import Namespace, Resource, fields as restx_fields
from werkzeug.datastructures import FileStorage
from app.community import service as community_service
from app.common.decorators import jwt_required
from app.common.exceptions import AppException

ns = Namespace('posts', description='Community post operations')

# File upload parser
upload_parser = ns.parser()
upload_parser.add_argument('photo', location='files', type=FileStorage, required=False, help='Photo file')
upload_parser.add_argument('title', location='form', type=str, required=True, help='Post title')
upload_parser.add_argument('content', location='form', type=str, required=False, help='Post content')
upload_parser.add_argument('allow_comments', location='form', type=str, required=False, default='true', help='Allow comments')

# Request models
update_post_model = ns.model('UpdatePostRequest', {
    'title': restx_fields.String(required=False, description='Post title'),
    'content': restx_fields.String(required=False, description='Post content'),
    'allow_comments': restx_fields.Boolean(required=False, description='Allow comments'),
})

# Response models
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


@ns.route('/')
class PostList(Resource):
    @ns.marshal_with(post_list_response)
    @ns.doc(description='List all active posts', params={
        'page': 'Page number (default 1)',
        'per_page': 'Items per page (default 20)',
    })
    def get(self):
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        result = community_service.list_posts(page=page, per_page=per_page)
        return result, 200

    @ns.expect(upload_parser)
    @ns.marshal_with(post_response, code=201)
    @ns.doc(description='Create a new post with optional photo upload', security='Bearer')
    @jwt_required
    def post(self):
        user_id = g.current_user['user_id']
        args = upload_parser.parse_args()

        allow_comments_str = args.get('allow_comments', 'true')
        allow_comments = allow_comments_str.lower() not in ('false', '0', 'no')

        result = community_service.create_post(
            user_id=user_id,
            title=args.get('title'),
            content=args.get('content'),
            allow_comments=allow_comments,
            photo_file=args.get('photo'),
        )
        return result, 201


@ns.route('/me')
class MyPosts(Resource):
    @ns.marshal_with(post_list_response)
    @ns.doc(description='List current user\'s posts', security='Bearer', params={
        'page': 'Page number (default 1)',
        'per_page': 'Items per page (default 20)',
    })
    @jwt_required
    def get(self):
        user_id = g.current_user['user_id']
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        result = community_service.list_user_posts(user_id=user_id, page=page, per_page=per_page)
        return result, 200


@ns.route('/<int:post_id>')
class PostDetail(Resource):
    @ns.marshal_with(post_response)
    @ns.doc(description='Get a post by ID')
    def get(self, post_id):
        result = community_service.get_post(post_id)
        return result, 200

    @ns.expect(update_post_model)
    @ns.marshal_with(post_response)
    @ns.doc(description='Update a post', security='Bearer')
    @jwt_required
    def put(self, post_id):
        user_id = g.current_user['user_id']
        data = request.get_json()
        result = community_service.update_post(
            post_id=post_id,
            user_id=user_id,
            title=data.get('title'),
            content=data.get('content'),
            allow_comments=data.get('allow_comments'),
        )
        return result, 200

    @ns.marshal_with(message_response)
    @ns.doc(description='Delete a post', security='Bearer')
    @jwt_required
    def delete(self, post_id):
        user_id = g.current_user['user_id']
        result = community_service.delete_post(post_id=post_id, user_id=user_id)
        return result, 200


@ns.route('/user/<int:user_id>')
class UserPosts(Resource):
    @ns.marshal_with(post_list_response)
    @ns.doc(description='List posts by a specific user', params={
        'page': 'Page number',
        'per_page': 'Items per page',
    })
    def get(self, user_id):
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        result = community_service.list_user_posts(user_id=user_id, page=page, per_page=per_page)
        return result, 200


@ns.errorhandler(AppException)
def handle_app_exception(error):
    return {'message': error.message}, error.status_code
