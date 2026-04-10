from app.infra_model.battle_vote_model import BattleVote
from app.infra_model.weekly_winner_model import WeeklyWinner
from app.infra_repository import battle_repository, post_repository, user_repository
from app.common.timezone import get_current_week_year
from app.common.exceptions import (
    NotFoundException, BadRequestException, ConflictException
)


def _serialize_battle_post(post):
    author = user_repository.find_by_id(post.user_id)
    return {
        'id': post.id,
        'title': post.title,
        'photo_url': post.photo_url,
        'thumbnail_url': post.thumbnail_url,
        'author_nickname': author.nickname if author else 'Unknown',
    }


def get_battle_pair(voter_id):
    week_year = get_current_week_year()
    voted_ids = battle_repository.get_voted_post_ids_for_week(voter_id, week_year)
    exclude_ids = list(voted_ids)

    posts = post_repository.get_random_active_posts(exclude_ids=exclude_ids, limit=2)

    if len(posts) < 2:
        return None

    return {
        'post_a': _serialize_battle_post(posts[0]),
        'post_b': _serialize_battle_post(posts[1]),
        'week_year': week_year,
    }


def submit_vote(voter_id, chosen_post_id, opponent_post_id):
    if chosen_post_id == opponent_post_id:
        raise BadRequestException('Chosen and opponent posts must be different')

    chosen_post = post_repository.find_active_by_id(chosen_post_id)
    if not chosen_post:
        raise NotFoundException('Chosen post not found')

    opponent_post = post_repository.find_active_by_id(opponent_post_id)
    if not opponent_post:
        raise NotFoundException('Opponent post not found')

    week_year = get_current_week_year()

    already_voted = battle_repository.check_already_voted_pair(
        voter_id, chosen_post_id, opponent_post_id, week_year
    )
    if already_voted:
        raise ConflictException('You have already voted on this pair this week')

    vote = BattleVote(
        voter_id=voter_id,
        chosen_post_id=chosen_post_id,
        opponent_post_id=opponent_post_id,
        week_year=week_year,
    )
    vote = battle_repository.create_vote(vote)

    return {
        'message': 'Vote recorded successfully',
        'vote_id': vote.id,
    }


def get_weekly_winner(week_year=None):
    if not week_year:
        week_year = get_current_week_year()

    existing_winner = battle_repository.find_weekly_winner(week_year)
    if existing_winner:
        post = post_repository.find_by_id(existing_winner.post_id)
        author = user_repository.find_by_id(existing_winner.user_id)
        return {
            'week_year': existing_winner.week_year,
            'post_id': existing_winner.post_id,
            'post_title': post.title if post else 'Unknown',
            'photo_url': post.photo_url if post else None,
            'author_nickname': author.nickname if author else 'Unknown',
            'total_votes': existing_winner.total_votes,
        }

    top_post_id, vote_count = battle_repository.get_top_post_for_week(week_year)
    if not top_post_id:
        return None

    post = post_repository.find_by_id(top_post_id)
    if not post:
        return None

    winner = WeeklyWinner(
        post_id=post.id,
        user_id=post.user_id,
        week_year=week_year,
        total_votes=vote_count,
    )
    winner = battle_repository.create_weekly_winner(winner)

    author = user_repository.find_by_id(post.user_id)
    return {
        'week_year': winner.week_year,
        'post_id': winner.post_id,
        'post_title': post.title,
        'photo_url': post.photo_url,
        'author_nickname': author.nickname if author else 'Unknown',
        'total_votes': winner.total_votes,
    }
