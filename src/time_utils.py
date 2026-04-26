from __future__ import annotations

from datetime import datetime, timezone


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def floor_to_5m(dt: datetime) -> datetime:
    dt = dt.astimezone(timezone.utc)
    floored_minute = dt.minute - (dt.minute % 5)
    return dt.replace(minute=floored_minute, second=0, microsecond=0)
