from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    polymarket_api_key: str = os.getenv("POLYMARKET_API_KEY", "")
    polymarket_api_secret: str = os.getenv("POLYMARKET_API_SECRET", "")
    polymarket_api_passphrase: str = os.getenv("POLYMARKET_API_PASSPHRASE", "")
    polymarket_private_key: str = os.getenv("POLYMARKET_PRIVATE_KEY", "")

    polymarket_base_url: str = os.getenv("POLYMARKET_BASE_URL", "https://clob.polymarket.com")
    btc_price_api_url: str = os.getenv(
        "BTC_PRICE_API_URL", "https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT"
    )

    # Strategy params
    beat_distance_usd: float = float(os.getenv("BEAT_DISTANCE_USD", "25"))
    entry_min_sec: int = int(os.getenv("ENTRY_MIN_SEC", "7"))
    entry_max_sec: int = int(os.getenv("ENTRY_MAX_SEC", "30"))
    slow_poll_sec: float = float(os.getenv("SLOW_POLL_SEC", "2.0"))
    fast_poll_sec: float = float(os.getenv("FAST_POLL_SEC", "0.2"))
    fast_zone_sec: int = int(os.getenv("FAST_ZONE_SEC", "35"))

    # Risk / execution
    dry_run: bool = os.getenv("DRY_RUN", "true").lower() == "true"
    order_size_usd: float = float(os.getenv("ORDER_SIZE_USD", "5"))
    max_slippage_bps: int = int(os.getenv("MAX_SLIPPAGE_BPS", "150"))
    min_book_liquidity_usd: float = float(os.getenv("MIN_BOOK_LIQUIDITY_USD", "50"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO")


settings = Settings()
