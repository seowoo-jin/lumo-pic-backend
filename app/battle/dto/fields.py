from flask_restx import fields

vote_id_field = {'id': fields.Integer(description='Vote ID')}
chosen_post_id_field = {'chosen_post_id': fields.Integer(description='Chosen post ID')}
opponent_post_id_field = {'opponent_post_id': fields.Integer(description='Opponent post ID')}
week_year_field = {'week_year': fields.String(description='Week-year string')}
total_votes_field = {'total_votes': fields.Integer(description='Total votes')}
