from flask_restx import Namespace, fields as restx_fields

ns = Namespace('battle', description='Battle operations')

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

no_pair_response = ns.model('NoPairResponse', {
    'message': restx_fields.String(description='Response message'),
})
