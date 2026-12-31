from datetime import datetime, timezone

def get_date_now():
    return datetime.now(tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S")