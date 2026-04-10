from app.extensions import db
from app.infra_model.comment_model import Comment
from app.common.enums import CommentStatus


def find_by_id(comment_id):
    return db.session.get(Comment, comment_id)


def create(comment):
    db.session.add(comment)
    db.session.commit()
    return comment


def update(comment):
    db.session.commit()
    return comment


def list_by_post(post_id, page=1, per_page=20):
    query = Comment.query.filter_by(
        post_id=post_id, status=CommentStatus.ACTIVE.value
    ).order_by(Comment.created_at.asc())
    return query.paginate(page=page, per_page=per_page, error_out=False)


def count_by_post(post_id):
    return Comment.query.filter_by(
        post_id=post_id, status=CommentStatus.ACTIVE.value
    ).count()
