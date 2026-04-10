from app.extensions import db
from app.infra_model.battle_vote_model import BattleVote
from app.infra_model.weekly_winner_model import WeeklyWinner
from sqlalchemy import func


def create_vote(vote):
    db.session.add(vote)
    db.session.commit()
    return vote


def get_voted_post_ids_for_week(voter_id, week_year):
    rows = db.session.query(
        BattleVote.chosen_post_id, BattleVote.opponent_post_id
    ).filter_by(
        voter_id=voter_id, week_year=week_year
    ).all()
    ids = set()
    for chosen, opponent in rows:
        ids.add(chosen)
        ids.add(opponent)
    return ids


def check_already_voted_pair(voter_id, post_id_a, post_id_b, week_year):
    return BattleVote.query.filter(
        BattleVote.voter_id == voter_id,
        BattleVote.week_year == week_year,
        (
            ((BattleVote.chosen_post_id == post_id_a) & (BattleVote.opponent_post_id == post_id_b)) |
            ((BattleVote.chosen_post_id == post_id_b) & (BattleVote.opponent_post_id == post_id_a))
        )
    ).first() is not None


def get_top_post_for_week(week_year):
    result = db.session.query(
        BattleVote.chosen_post_id,
        func.count(BattleVote.id).label('vote_count')
    ).filter_by(
        week_year=week_year
    ).group_by(
        BattleVote.chosen_post_id
    ).order_by(
        func.count(BattleVote.id).desc()
    ).first()

    if result:
        return result[0], result[1]
    return None, 0


def find_weekly_winner(week_year):
    return WeeklyWinner.query.filter_by(week_year=week_year).first()


def create_weekly_winner(winner):
    db.session.add(winner)
    db.session.commit()
    return winner


def get_weekly_winners(page=1, per_page=10):
    query = WeeklyWinner.query.order_by(WeeklyWinner.week_year.desc())
    return query.paginate(page=page, per_page=per_page, error_out=False)
