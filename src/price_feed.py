from __future__ import annotations

import time
from typing import Any

import requests

from .config import settings


class PriceFeedError(Exception):
    pass


class BTCPriceFeed:
    def __init__(self, api_url: str | None = None, session: requests.Session | None = None):
        self.api_url = api_url or settings.btc_price_api_url
        self.session = session or requests.Session()

    def _validate_payload(self, payload: dict[str, Any]) -> float:
        if "price" not in payload:
            raise PriceFeedError("Schema invalid: missing 'price'")
        try:
            price = float(payload["price"])
        except (TypeError, ValueError) as exc:
            raise PriceFeedError("Schema invalid: 'price' should be numeric") from exc
        if price <= 0:
            raise PriceFeedError("Price must be positive")
        return price

    def get_price(self, retries: int = 3, retry_delay: float = 0.5) -> float:
        last_err: Exception | None = None
        for _ in range(retries):
            try:
                resp = self.session.get(self.api_url, timeout=5)
                resp.raise_for_status()
                data = resp.json()
                return self._validate_payload(data)
            except (requests.RequestException, ValueError, PriceFeedError) as exc:
                last_err = exc
                time.sleep(retry_delay)
        raise PriceFeedError(f"Failed fetching BTC price after retries: {last_err}")
