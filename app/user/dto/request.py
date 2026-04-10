from flask_restx import Namespace, fields as restx_fields

ns = Namespace('users', description='User operations')

update_profile_request = ns.model('UpdateProfileRequest', {
    'nickname': restx_fields.String(required=False, description='New nickname'),
    'profile_image_url': restx_fields.String(required=False, description='New profile image URL'),
})

change_password_request = ns.model('ChangePasswordRequest', {
    'current_password': restx_fields.String(required=True, description='Current password'),
    'new_password': restx_fields.String(required=True, description='New password'),
})

withdraw_request = ns.model('WithdrawRequest', {
    'password': restx_fields.String(required=False, description='Password confirmation (for local accounts)'),
})
