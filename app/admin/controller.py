from flask import request, g
from flask_restx import Namespace, Resource, fields as restx_fields
from app.admin import service as admin_service
from app.common.decorators import admin_required
from app.common.exceptions import AppException

ns = Namespace('admin', description='Admin operations')

# Request models
ban_user_model = ns.model('BanUserRequest', {
    'reason': restx_fields.String(required=True, description='Reason for banning'),
})

unban_user_model = ns.model('UnbanUserRequest', {
    'reason': restx_fields.String(required=True, description='Reason for unbanning'),
})

force_delete_post_model = ns.model('ForceDeletePostRequest', {
    'reason': restx_fields.String(required=True, description='Reason for force deleting'),
})

view_personal_info_model = ns.model('ViewPersonalInfoRequest', {
    'reason': restx_fields.String(required=True, description='Reason for viewing personal info'),
})

# Response models
dashboard_response = ns.model('DashboardResponse', {
    'total_users': restx_fields.Integer(description='Total users'),
    'total_posts': restx_fields.Integer(description='Total posts'),
    'weekly_active_users': restx_fields.Integer(description='Weekly active users'),
    'active_users': restx_fields.Integer(description='Active users'),
    'banned_users': restx_fields.Integer(description='Banned users'),
    'active_posts': restx_fields.Integer(description='Active posts'),
})

admin_user_info = ns.model('AdminUserInfo', {
    'id': restx_fields.Integer(description='User ID'),
    'nickname': restx_fields.String(description='User nickname'),
    'email_masked': restx_fields.String(description='Masked email'),
    'role': restx_fields.String(description='User role'),
    'status': restx_fields.String(description='User status'),
    'auth_provider': restx_fields.String(description='Auth provider'),
    'created_at': restx_fields.String(description='Created at'),
})

user_search_response = ns.model('UserSearchResponse', {
    'items': restx_fields.List(restx_fields.Nested(admin_user_info)),
    'total': restx_fields.Integer(description='Total items'),
    'page': restx_fields.Integer(description='Current page'),
    'per_page': restx_fields.Integer(description='Items per page'),
    'pages': restx_fields.Integer(description='Total pages'),
})

personal_info_response = ns.model('PersonalInfoResponse', {
    'id': restx_fields.Integer(description='User ID'),
    'email': restx_fields.String(description='Unmasked email'),
    'nickname': restx_fields.String(description='Nickname'),
    'auth_provider': restx_fields.String(description='Auth provider'),
    'status': restx_fields.String(description='User status'),
    'created_at': restx_fields.String(description='Created at'),
})

message_response = ns.model('AdminMessageResponse', {
    'message': restx_fields.String(description='Response message'),
})


@ns.route('/dashboard')
class Dashboard(Resource):
    @ns.marshal_with(dashboard_response)
    @ns.doc(description='Get admin dashboard stats', security='Bearer')
    @admin_required
    def get(self):
        result = admin_service.get_dashboard()
        return result, 200


admin_post_info = ns.model('AdminPostInfo', {
    'id': restx_fields.Integer(description='Post ID'),
    'title': restx_fields.String(description='Post title'),
    'content': restx_fields.String(description='Post content'),
    'photo_url': restx_fields.String(description='Photo URL'),
    'thumbnail_url': restx_fields.String(description='Thumbnail URL'),
    'status': restx_fields.String(description='Post status'),
    'view_count': restx_fields.Integer(description='View count'),
    'author': restx_fields.Raw(description='Author info'),
    'created_at': restx_fields.String(description='Created at'),
    'updated_at': restx_fields.String(description='Updated at'),
})

post_search_response = ns.model('PostSearchResponse', {
    'items': restx_fields.List(restx_fields.Nested(admin_post_info)),
    'total': restx_fields.Integer(description='Total items'),
    'page': restx_fields.Integer(description='Current page'),
    'per_page': restx_fields.Integer(description='Items per page'),
    'pages': restx_fields.Integer(description='Total pages'),
})


@ns.route('/posts')
class PostSearch(Resource):
    @ns.marshal_with(post_search_response)
    @ns.doc(description='Search posts with pagination', security='Bearer', params={
        'keyword': 'Search keyword (title)',
        'page': 'Page number',
        'per_page': 'Items per page',
    })
    @admin_required
    def get(self):
        keyword = request.args.get('keyword')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        result = admin_service.search_posts(keyword=keyword, page=page, per_page=per_page)
        return result, 200


@ns.route('/users')
class UserSearch(Resource):
    @ns.marshal_with(user_search_response)
    @ns.doc(description='Search users with pagination', security='Bearer', params={
        'keyword': 'Search keyword (nickname)',
        'page': 'Page number',
        'per_page': 'Items per page',
    })
    @admin_required
    def get(self):
        keyword = request.args.get('keyword')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        result = admin_service.search_users(keyword=keyword, page=page, per_page=per_page)
        return result, 200


@ns.route('/users/<int:user_id>/ban')
class BanUser(Resource):
    @ns.expect(ban_user_model)
    @ns.marshal_with(message_response)
    @ns.doc(description='Ban a user', security='Bearer')
    @admin_required
    def post(self, user_id):
        admin_id = g.current_user['user_id']
        data = request.get_json()
        result = admin_service.ban_user(
            admin_id=admin_id,
            target_user_id=user_id,
            reason=data.get('reason'),
        )
        return result, 200


@ns.route('/users/<int:user_id>/unban')
class UnbanUser(Resource):
    @ns.expect(unban_user_model)
    @ns.marshal_with(message_response)
    @ns.doc(description='Unban a user', security='Bearer')
    @admin_required
    def post(self, user_id):
        admin_id = g.current_user['user_id']
        data = request.get_json()
        result = admin_service.unban_user(
            admin_id=admin_id,
            target_user_id=user_id,
            reason=data.get('reason'),
        )
        return result, 200


@ns.route('/users/<int:user_id>/personal-info')
class ViewPersonalInfo(Resource):
    @ns.expect(view_personal_info_model)
    @ns.marshal_with(personal_info_response)
    @ns.doc(description='View unmasked personal info (logged)', security='Bearer')
    @admin_required
    def post(self, user_id):
        admin_id = g.current_user['user_id']
        data = request.get_json()
        result = admin_service.view_personal_info(
            admin_id=admin_id,
            target_user_id=user_id,
            reason=data.get('reason'),
        )
        return result, 200


@ns.route('/posts/<int:post_id>/force-delete')
class ForceDeletePost(Resource):
    @ns.expect(force_delete_post_model)
    @ns.marshal_with(message_response)
    @ns.doc(description='Force delete a post', security='Bearer')
    @admin_required
    def post(self, post_id):
        admin_id = g.current_user['user_id']
        data = request.get_json()
        result = admin_service.force_delete_post(
            admin_id=admin_id,
            post_id=post_id,
            reason=data.get('reason'),
        )
        return result, 200


@ns.errorhandler(AppException)
def handle_app_exception(error):
    return {'message': error.message}, error.status_code
