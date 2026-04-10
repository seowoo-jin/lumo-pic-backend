from flask_restx import fields

total_users_field = {'total_users': fields.Integer(description='Total users')}
total_posts_field = {'total_posts': fields.Integer(description='Total posts')}
weekly_active_users_field = {'weekly_active_users': fields.Integer(description='Weekly active users')}
reason_field = {'reason': fields.String(description='Reason for action')}
