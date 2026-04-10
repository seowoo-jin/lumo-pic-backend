import enum


class UserRole(str, enum.Enum):
    USER = 'USER'
    ADMIN = 'ADMIN'


class AuthProvider(str, enum.Enum):
    LOCAL = 'LOCAL'
    GOOGLE = 'GOOGLE'


class PostStatus(str, enum.Enum):
    ACTIVE = 'ACTIVE'
    DELETED = 'DELETED'
    FORCE_DELETED = 'FORCE_DELETED'


class CommentStatus(str, enum.Enum):
    ACTIVE = 'ACTIVE'
    DELETED = 'DELETED'


class UserStatus(str, enum.Enum):
    ACTIVE = 'ACTIVE'
    BANNED = 'BANNED'
    WITHDRAWN = 'WITHDRAWN'


class AdminAction(str, enum.Enum):
    BAN_USER = 'BAN_USER'
    UNBAN_USER = 'UNBAN_USER'
    FORCE_DELETE_POST = 'FORCE_DELETE_POST'
    VIEW_PERSONAL_INFO = 'VIEW_PERSONAL_INFO'
