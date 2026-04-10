from app.extensions import db
from app.infra_model.user_model import User
from app.common.enums import UserStatus


def find_by_id(user_id):
    return db.session.get(User, user_id)


def find_by_nickname(nickname):
    return User.query.filter_by(nickname=nickname).first()


def find_by_email_hash(email_hash):
    return User.query.filter_by(email_hash=email_hash).first()


def find_by_email_encrypted(encrypted_email):
    """Deprecated: use find_by_email_hash instead."""
    return User.query.filter_by(email=encrypted_email).first()


def find_all_by_email_hash(email_hash):
    return User.query.filter_by(email_hash=email_hash).all()


def create(user):
    db.session.add(user)
    db.session.commit()
    return user


def update(user):
    db.session.commit()
    return user


def search_users(keyword=None, page=1, per_page=20):
    query = User.query
    if keyword:
        query = query.filter(User.nickname.ilike(f'%{keyword}%'))
    query = query.order_by(User.created_at.desc())
    return query.paginate(page=page, per_page=per_page, error_out=False)


def count_all():
    return User.query.count()


def count_active():
    return User.query.filter_by(status=UserStatus.ACTIVE.value).count()


def count_by_status(status):
    return User.query.filter_by(status=status).count()
