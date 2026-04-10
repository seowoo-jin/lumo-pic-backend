from app.extensions import db
from app.common.timezone import utc_now


class WeeklyWinner(db.Model):
    __tablename__ = 'weekly_winners'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    post_id = db.Column(db.Integer, db.ForeignKey('posts.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    week_year = db.Column(db.String(20), unique=True, nullable=False, index=True)
    total_votes = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    post = db.relationship('Post', foreign_keys=[post_id])
    user = db.relationship('User', foreign_keys=[user_id])

    def __repr__(self):
        return f'<WeeklyWinner {self.week_year}>'
