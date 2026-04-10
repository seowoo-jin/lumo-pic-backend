from datetime import datetime, timezone, timedelta

SEOUL_TZ = timezone(timedelta(hours=9))


def utc_now():
    return datetime.now(timezone.utc)


def to_seoul(dt):
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(SEOUL_TZ)


def seoul_now():
    return datetime.now(SEOUL_TZ)


def get_current_week_year():
    now = seoul_now()
    return now.strftime('%Y-W%W')


def format_datetime(dt):
    if dt is None:
        return None
    return to_seoul(dt).strftime('%Y-%m-%d %H:%M:%S')
