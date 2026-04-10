from app.extensions import db
from app.infra_model.post_model import Post
from app.common.enums import PostStatus
from sqlalchemy import func


def find_by_id(post_id):
    return db.session.get(Post, post_id)


def find_active_by_id(post_id):
    return Post.query.filter_by(id=post_id, status=PostStatus.ACTIVE.value).first()


def create(post):
    db.session.add(post)
    db.session.commit()
    return post


def update(post):
    db.session.commit()
    return post


def list_active(page=1, per_page=20):
    query = Post.query.filter_by(status=PostStatus.ACTIVE.value).order_by(Post.created_at.desc())
    return query.paginate(page=page, per_page=per_page, error_out=False)


def list_by_user(user_id, page=1, per_page=20):
    query = Post.query.filter_by(
        user_id=user_id, status=PostStatus.ACTIVE.value
    ).order_by(Post.created_at.desc())
    return query.paginate(page=page, per_page=per_page, error_out=False)


def search_posts(keyword=None, page=1, per_page=20):
    query = Post.query.order_by(Post.created_at.desc())
    if keyword:
        query = query.filter(Post.title.ilike(f'%{keyword}%'))
    return query.paginate(page=page, per_page=per_page, error_out=False)


def count_all():
    return Post.query.count()


def count_active():
    return Post.query.filter_by(status=PostStatus.ACTIVE.value).count()


def get_random_active_posts(exclude_ids, limit=2):
    query = Post.query.filter_by(status=PostStatus.ACTIVE.value)
    if exclude_ids:
        query = query.filter(~Post.id.in_(exclude_ids))
    return query.order_by(func.random()).limit(limit).all()


def increment_view_count(post_id):
    post = db.session.get(Post, post_id)
    if post:
        post.view_count = post.view_count + 1
        db.session.commit()
    return post
