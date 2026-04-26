from __future__ import annotations

import time

from .config import settings
from .execution import ExecutionService
from .logger import get_logger
from .polymarket_client import PolymarketClient
from .price_feed import BTCPriceFeed
from .strategy_sniper import StrategySniper
from .time_utils import utc_now
from .window_engine import WindowEngine

log = get_logger(__name__)


def run() -> None:
    client = PolymarketClient()
    feed = BTCPriceFeed()
    window_engine = WindowEngine()
    strategy = StrategySniper()
    execution = ExecutionService(client)

    current_window_id = None
    beat_price = None

    while True:
        now = utc_now()
        window = window_engine.get_window_state(now)

        if current_window_id != window.window_id:
            current_window_id = window.window_id
            beat_price = None
            execution.reset_window(current_window_id)
            log.info("New window: %s", current_window_id)

        last_price = feed.get_price()
        if beat_price is None:
            beat_price = last_price
            log.info("Beat price set: %s for window %s", beat_price, current_window_id)

        remaining = window_engine.remaining_seconds(now, window)
        decision = strategy.evaluate(beat_price=beat_price, last_price=last_price, remaining_sec=remaining)

        market = client.fetch_active_btc_5m_market()
        if market and decision.signal.value in market:
            token_id = market[decision.signal.value]
            result = execution.maybe_execute(
                window_id=current_window_id,
                beat=beat_price,
                last_price=last_price,
                remaining=remaining,
                signal=decision.signal,
                token_id=token_id,
            )
            log.info("Decision=%s result=%s", decision, result)
        else:
            log.info("Decision=%s (no market/token available)", decision)

        poll_interval = settings.fast_poll_sec if remaining <= settings.fast_zone_sec else settings.slow_poll_sec
        time.sleep(poll_interval)


if __name__ == "__main__":
    run()
