from flask import request, g
from flask_restx import Namespace, Resource, fields as restx_fields
from app.user import service as user_service
from app.common.decorators import jwt_required
from app.common.exceptions import AppException

ns = Namespace('users', description='User operations')

# Request models
update_profile_model = ns.model('UpdateProfileRequest', {
    'nickname': restx_fields.String(required=False, description='New nickname'),
    'profile_image_url': restx_fields.String(required=False, description='New profile image URL'),
})

change_password_model = ns.model('ChangePasswordRequest', {
    'current_password': restx_fields.String(required=True, description='Current password'),
    'new_password': restx_fields.String(required=True, description='New password'),
})

withdraw_model = ns.model('WithdrawRequest', {
    'password': restx_fields.String(required=False, description='Password confirmation'),
})

# Response models
user_profile_response = ns.model('UserProfileResponse', {
    'id': restx_fields.Integer(description='User ID'),
    'nickname': restx_fields.String(description='User nickname'),
    'email': restx_fields.String(description='User email (masked)'),
    'role': restx_fields.String(description='User role'),
    'status': restx_fields.String(description='User status'),
    'auth_provider': restx_fields.String(description='Auth provider'),
    'profile_image_url': restx_fields.String(description='Profile image URL'),
    'created_at': restx_fields.String(description='Created at'),
})

message_response = ns.model('UserMessageResponse', {
    'message': restx_fields.String(description='Response message'),
})


nickname_check_response = ns.model('NicknameCheckResponse', {
    'available': restx_fields.Boolean(description='Whether the nickname is available'),
    'message': restx_fields.String(description='Result message'),
})


@ns.route('/check-nickname')
class CheckNickname(Resource):
    @ns.marshal_with(nickname_check_response)
    @ns.doc(description='Check if a nickname is available', params={
        'nickname': 'Nickname to check',
    })
    def get(self):
        nickname = request.args.get('nickname')
        if not nickname:
            return {'available': False, 'message': 'Nickname is required'}, 200
        result = user_service.check_nickname(nickname)
        return result, 200


@ns.route('/me')
class MyProfile(Resource):
    @ns.marshal_with(user_profile_response)
    @ns.doc(description='Get current user profile', security='Bearer')
    @jwt_required
    def get(self):
        user_id = g.current_user['user_id']
        result = user_service.get_profile(user_id)
        return result, 200

    @ns.expect(update_profile_model)
    @ns.marshal_with(user_profile_response)
    @ns.doc(description='Update current user profile', security='Bearer')
    @jwt_required
    def put(self):
        user_id = g.current_user['user_id']
        data = request.get_json()
        result = user_service.update_profile(
            user_id=user_id,
            nickname=data.get('nickname'),
            profile_image_url=data.get('profile_image_url'),
        )
        return result, 200

    @ns.expect(withdraw_model)
    @ns.marshal_with(message_response)
    @ns.doc(description='Withdraw account (DELETE /me alias)', security='Bearer')
    @jwt_required
    def delete(self):
        user_id = g.current_user['user_id']
        data = request.get_json() or {}
        result = user_service.withdraw(
            user_id=user_id,
            password=data.get('password'),
        )
        return result, 200


@ns.route('/me/password')
class ChangePassword(Resource):
    @ns.expect(change_password_model)
    @ns.marshal_with(message_response)
    @ns.doc(description='Change password', security='Bearer')
    @jwt_required
    def put(self):
        user_id = g.current_user['user_id']
        data = request.get_json()
        result = user_service.change_password(
            user_id=user_id,
            current_password=data.get('current_password'),
            new_password=data.get('new_password'),
        )
        return result, 200


@ns.route('/me/withdraw')
class Withdraw(Resource):
    @ns.expect(withdraw_model)
    @ns.marshal_with(message_response)
    @ns.doc(description='Withdraw account', security='Bearer')
    @jwt_required
    def post(self):
        user_id = g.current_user['user_id']
        data = request.get_json()
        result = user_service.withdraw(
            user_id=user_id,
            password=data.get('password'),
        )
        return result, 200


@ns.route('/<int:user_id>')
class UserProfile(Resource):
    @ns.marshal_with(user_profile_response)
    @ns.doc(description='Get user profile by ID')
    def get(self, user_id):
        result = user_service.get_profile(user_id)
        return result, 200


@ns.errorhandler(AppException)
def handle_app_exception(error):
    return {'message': error.message}, error.status_code
