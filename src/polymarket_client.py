from __future__ import annotations

import hashlib
import hmac
import json
import time
from typing import Any

import requests

from .config import settings


class PolymarketClient:
    def __init__(self, base_url: str | None = None, session: requests.Session | None = None):
        self.base_url = (base_url or settings.polymarket_base_url).rstrip("/")
        self.session = session or requests.Session()

    def _sign(self, method: str, path: str, body: str = "") -> dict[str, str]:
        ts = str(int(time.time()))
        prehash = f"{ts}{method.upper()}{path}{body}"
        signature = hmac.new(
            settings.polymarket_api_secret.encode("utf-8"),
            prehash.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

        return {
            "POLY-API-KEY": settings.polymarket_api_key,
            "POLY-API-SIGNATURE": signature,
            "POLY-API-TIMESTAMP": ts,
            "POLY-API-PASSPHRASE": settings.polymarket_api_passphrase,
            "Content-Type": "application/json",
        }

    def _request(self, method: str, path: str, *, json_body: dict[str, Any] | None = None) -> Any:
        body = "" if not json_body else json.dumps(json_body, separators=(",", ":"))
        headers = self._sign(method, path, body)
        url = f"{self.base_url}{path}"
        response = self.session.request(method, url, headers=headers, json=json_body, timeout=10)
        response.raise_for_status()
        return response.json()

    def fetch_active_btc_5m_market(self) -> dict[str, Any] | None:
        markets = self._request("GET", "/markets")
        for market in markets.get("data", []):
            question = str(market.get("question", "")).lower()
            if "btc" in question and "5-minute" in question and "up/down" in question and market.get("active"):
                return market
        return None

    def fetch_orderbook(self, token_id: str) -> dict[str, Any]:
        return self._request("GET", f"/book?token_id={token_id}")

    def fetch_quote(self, token_id: str) -> dict[str, Any]:
        return self._request("GET", f"/quote?token_id={token_id}")

    def submit_order(self, token_id: str, side: str, price: float, size: float) -> dict[str, Any]:
        payload = {
            "token_id": token_id,
            "side": side,
            "price": price,
            "size": size,
            "private_key": settings.polymarket_private_key,
        }
        return self._request("POST", "/orders", json_body=payload)

    def get_order_status(self, order_id: str) -> dict[str, Any]:
        return self._request("GET", f"/orders/{order_id}")
