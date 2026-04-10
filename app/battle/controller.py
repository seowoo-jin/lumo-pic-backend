from flask import request, g
from flask_restx import Namespace, Resource, fields as restx_fields
from app.battle import service as battle_service
from app.common.decorators import jwt_required
from app.common.exceptions import AppException

ns = Namespace('battle', description='Battle operations')

# Request models
vote_model = ns.model('VoteRequest', {
    'chosen_post_id': restx_fields.Integer(required=True, description='The post ID you vote for'),
    'opponent_post_id': restx_fields.Integer(required=True, description='The opponent post ID'),
})

# Response models
battle_post_info = ns.model('BattlePostInfo', {
    'id': restx_fields.Integer(description='Post ID'),
    'title': restx_fields.String(description='Post title'),
    'photo_url': restx_fields.String(description='Photo URL'),
    'thumbnail_url': restx_fields.String(description='Thumbnail URL'),
    'author_nickname': restx_fields.String(description='Author nickname'),
})

battle_pair_response = ns.model('BattlePairResponse', {
    'post_a': restx_fields.Nested(battle_post_info),
    'post_b': restx_fields.Nested(battle_post_info),
    'week_year': restx_fields.String(description='Current week-year'),
})

vote_response = ns.model('VoteResponse', {
    'message': restx_fields.String(description='Response message'),
    'vote_id': restx_fields.Integer(description='Vote ID'),
})

weekly_winner_response = ns.model('WeeklyWinnerResponse', {
    'week_year': restx_fields.String(description='Week-year'),
    'post_id': restx_fields.Integer(description='Winning post ID'),
    'post_title': restx_fields.String(description='Winning post title'),
    'photo_url': restx_fields.String(description='Winning photo URL'),
    'author_nickname': restx_fields.String(description='Author nickname'),
    'total_votes': restx_fields.Integer(description='Total votes'),
})

message_response = ns.model('BattleMessageResponse', {
    'message': restx_fields.String(description='Response message'),
})


@ns.route('/pair')
class BattlePair(Resource):
    @ns.doc(description='Get a random pair of posts for battle', security='Bearer')
    @jwt_required
    def get(self):
        voter_id = g.current_user['user_id']
        result = battle_service.get_battle_pair(voter_id)
        if result is None:
            return {'message': 'No more pairs available for this week'}, 200
        return result, 200


@ns.route('/vote')
class BattleVote(Resource):
    @ns.expect(vote_model)
    @ns.marshal_with(vote_response, code=201)
    @ns.doc(description='Submit a vote for a battle pair', security='Bearer')
    @jwt_required
    def post(self):
        voter_id = g.current_user['user_id']
        data = request.get_json()
        result = battle_service.submit_vote(
            voter_id=voter_id,
            chosen_post_id=data.get('chosen_post_id'),
            opponent_post_id=data.get('opponent_post_id'),
        )
        return result, 201


@ns.route('/weekly-winner')
class WeeklyWinner(Resource):
    @ns.doc(description='Get the weekly winner (lazily computed)', params={
        'week_year': 'Week-year string (e.g., 2026-W15). Defaults to current week.',
    })
    def get(self):
        week_year = request.args.get('week_year')
        result = battle_service.get_weekly_winner(week_year)
        if result is None:
            return {'message': 'No winner for this week yet'}, 200
        return result, 200


@ns.errorhandler(AppException)
def handle_app_exception(error):
    return {'message': error.message}, error.status_code
