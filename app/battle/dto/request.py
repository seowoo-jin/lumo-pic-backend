from flask_restx import Namespace, fields as restx_fields

ns = Namespace('battle', description='Battle operations')

vote_request = ns.model('VoteRequest', {
    'chosen_post_id': restx_fields.Integer(required=True, description='The post ID you vote for'),
    'opponent_post_id': restx_fields.Integer(required=True, description='The opponent post ID'),
})
