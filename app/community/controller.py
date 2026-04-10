from flask import request, g
from flask_restx import Namespace, Resource, fields as restx_fields
from app.community import service as community_service
from app.common.decorators import jwt_required
from app.common.exceptions import AppException
from app.common.s3 import generate_presigned_upload_url
from app.common.constants import ALLOWED_IMAGE_EXTENSIONS

ns = Namespace('posts', description='Community post operations')

# Request models
create_post_model = ns.model('CreatePostRequest', {
    'title': restx_fields.String(required=True, description='Post title'),
    'content': restx_fields.String(required=False, description='Post content'),
    'allow_comments': restx_fields.Boolean(required=False, default=True, description='Allow comments'),
    's3_key': restx_fields.String(required=True, description='S3 key from presigned upload'),
})

update_post_model = ns.model('UpdatePostRequest', {
    'title': restx_fields.String(required=False, description='Post title'),
    'content': restx_fields.String(required=False, description='Post content'),
    'allow_comments': restx_fields.Boolean(required=False, description='Allow comments'),
})

presigned_request_model = ns.model('PresignedUrlRequest', {
    'filename': restx_fields.String(required=True, description='Original filename'),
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

presigned_response = ns.model('PresignedUrlResponse', {
    'upload_url': restx_fields.String(description='Presigned PUT URL'),
    's3_key': restx_fields.String(description='S3 object key'),
    'content_type': restx_fields.String(description='Content-Type for upload'),
})

message_response = ns.model('PostMessageResponse', {
    'message': restx_fields.String(description='Response message'),
})


@ns.route('/presigned-url')
class PresignedUrl(Resource):
    @ns.expect(presigned_request_model)
    @ns.marshal_with(presigned_response)
    @ns.doc(description='Get a presigned URL for direct S3 upload', security='Bearer')
    @jwt_required
    def post(self):
        data = request.get_json()
        filename = data.get('filename', '')
        if not filename:
            return {'message': 'filename is required'}, 400

        ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
        if ext not in ALLOWED_IMAGE_EXTENSIONS:
            return {'message': f'Allowed extensions: {", ".join(ALLOWED_IMAGE_EXTENSIONS)}'}, 400

        upload_url, s3_key, content_type = generate_presigned_upload_url(filename)
        return {
            'upload_url': upload_url,
            's3_key': s3_key,
            'content_type': content_type,
        }, 200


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

    @ns.expect(create_post_model)
    @ns.marshal_with(post_response, code=201)
    @ns.doc(description='Create a new post (after uploading photo via presigned URL)', security='Bearer')
    @jwt_required
    def post(self):
        user_id = g.current_user['user_id']
        data = request.get_json()

        result = community_service.create_post(
            user_id=user_id,
            title=data.get('title'),
            content=data.get('content'),
            allow_comments=data.get('allow_comments', True),
            s3_key=data.get('s3_key'),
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
