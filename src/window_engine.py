from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from .time_utils import floor_to_5m


@dataclass(frozen=True)
class WindowState:
    window_start: datetime
    window_end: datetime
    window_id: str
    beat_price: float | None = None


class WindowEngine:
    def get_window_state(self, now: datetime) -> WindowState:
        start = floor_to_5m(now)
        end = start + timedelta(minutes=5)
        return WindowState(
            window_start=start,
            window_end=end,
            window_id=start.strftime("%Y%m%dT%H%M%SZ"),
        )

    def remaining_seconds(self, now: datetime, window: WindowState) -> float:
        now_utc = now.astimezone(timezone.utc)
        return max(0.0, (window.window_end - now_utc).total_seconds())

    def set_beat_price_if_needed(self, window: WindowState, price: float) -> WindowState:
        if window.beat_price is None:
            return WindowState(
                window_start=window.window_start,
                window_end=window.window_end,
                window_id=window.window_id,
                beat_price=price,
            )
        return window
