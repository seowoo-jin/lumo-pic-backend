from flask_restx import Namespace, fields as restx_fields

ns = Namespace('admin', description='Admin operations')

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
