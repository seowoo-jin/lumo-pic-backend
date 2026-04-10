from flask_restx import Namespace, fields as restx_fields

ns = Namespace('admin', description='Admin operations')

ban_user_request = ns.model('BanUserRequest', {
    'reason': restx_fields.String(required=True, description='Reason for banning'),
})

unban_user_request = ns.model('UnbanUserRequest', {
    'reason': restx_fields.String(required=True, description='Reason for unbanning'),
})

force_delete_post_request = ns.model('ForceDeletePostRequest', {
    'reason': restx_fields.String(required=True, description='Reason for force deleting'),
})

view_personal_info_request = ns.model('ViewPersonalInfoRequest', {
    'reason': restx_fields.String(required=True, description='Reason for viewing personal info'),
})
