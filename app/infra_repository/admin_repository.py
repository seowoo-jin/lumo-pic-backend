from app.extensions import db
from app.infra_model.admin_log_model import AdminLog
from app.infra_model.user_model import User
from app.infra_model.post_model import Post
from app.common.enums import UserStatus
from app.common.timezone import utc_now
from datetime import timedelta


def create_log(admin_log):
    db.session.add(admin_log)
    db.session.commit()
    return admin_log


def get_logs(page=1, per_page=20):
    query = AdminLog.query.order_by(AdminLog.created_at.desc())
    return query.paginate(page=page, per_page=per_page, error_out=False)


def count_weekly_active_users():
    one_week_ago = utc_now() - timedelta(days=7)
    count = db.session.query(Post.user_id).filter(
        Post.created_at >= one_week_ago
    ).distinct().count()
    return count
