from app.extensions import db
from app.common.timezone import utc_now


class BattleVote(db.Model):
    __tablename__ = 'battle_votes'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    voter_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    chosen_post_id = db.Column(db.Integer, db.ForeignKey('posts.id'), nullable=False)
    opponent_post_id = db.Column(db.Integer, db.ForeignKey('posts.id'), nullable=False)
    week_year = db.Column(db.String(20), nullable=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    voter = db.relationship('User', foreign_keys=[voter_id])
    chosen_post = db.relationship('Post', foreign_keys=[chosen_post_id])
    opponent_post = db.relationship('Post', foreign_keys=[opponent_post_id])

    def __repr__(self):
        return f'<BattleVote {self.id}>'
