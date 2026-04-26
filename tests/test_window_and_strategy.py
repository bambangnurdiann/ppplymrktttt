from datetime import datetime, timezone

from src.strategy_sniper import Signal, StrategySniper
from src.window_engine import WindowEngine


def test_window_floor_and_remaining():
    engine = WindowEngine()
    now = datetime(2026, 1, 1, 12, 3, 10, tzinfo=timezone.utc)
    state = engine.get_window_state(now)
    assert state.window_id == "20260101T120000Z"
    assert round(engine.remaining_seconds(now, state), 1) == 110.0


def test_signal_up_down_skip():
    strat = StrategySniper()
    assert strat.evaluate(beat_price=100000, last_price=100026, remaining_sec=20).signal == Signal.UP
    assert strat.evaluate(beat_price=100000, last_price=99974, remaining_sec=20).signal == Signal.DOWN
    assert strat.evaluate(beat_price=100000, last_price=100010, remaining_sec=20).signal == Signal.SKIP
    assert strat.evaluate(beat_price=100000, last_price=100040, remaining_sec=5).signal == Signal.SKIP
