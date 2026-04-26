from __future__ import annotations

from dataclasses import dataclass

from .config import settings
from .logger import get_logger
from .polymarket_client import PolymarketClient
from .strategy_sniper import Signal

log = get_logger(__name__)


@dataclass
class ExecutionResult:
    sent: bool
    order_id: str | None
    reason: str


class ExecutionService:
    def __init__(self, client: PolymarketClient):
        self.client = client
        self._sent_windows: set[str] = set()

    def reset_window(self, window_id: str) -> None:
        # keep only current window to avoid unbounded memory
        self._sent_windows = {w for w in self._sent_windows if w == window_id}

    def _liquidity_ok(self, orderbook: dict) -> bool:
        bids = orderbook.get("bids", [])
        asks = orderbook.get("asks", [])
        total = 0.0
        for level in bids[:5] + asks[:5]:
            total += float(level.get("price", 0)) * float(level.get("size", 0))
        return total >= settings.min_book_liquidity_usd

    def _slippage_ok(self, quote: dict) -> bool:
        slippage_bps = float(quote.get("slippage_bps", 0))
        return slippage_bps <= settings.max_slippage_bps

    def maybe_execute(
        self,
        *,
        window_id: str,
        beat: float,
        last_price: float,
        remaining: float,
        signal: Signal,
        token_id: str,
    ) -> ExecutionResult:
        if signal == Signal.SKIP:
            return ExecutionResult(False, None, "No actionable signal")
        if window_id in self._sent_windows:
            return ExecutionResult(False, None, "One Bet per Window already used")

        book = self.client.fetch_orderbook(token_id)
        quote = self.client.fetch_quote(token_id)
        if not self._liquidity_ok(book):
            return ExecutionResult(False, None, "Insufficient liquidity")
        if not self._slippage_ok(quote):
            return ExecutionResult(False, None, "Slippage too high")

        if settings.dry_run:
            fake_id = f"dryrun-{window_id}-{signal.value}"
            self._sent_windows.add(window_id)
            log.info(
                "DRY RUN order | window_id=%s beat=%s last_price=%s remaining=%.3f signal=%s order_id=%s",
                window_id,
                beat,
                last_price,
                remaining,
                signal.value,
                fake_id,
            )
            return ExecutionResult(True, fake_id, "Dry-run success")

        side = "BUY"
        order = self.client.submit_order(token_id=token_id, side=side, price=float(quote["price"]), size=settings.order_size_usd)
        order_id = str(order.get("order_id"))
        status = self.client.get_order_status(order_id)
        if status.get("status") in {"filled", "partially_filled", "open"}:
            self._sent_windows.add(window_id)
            log.info(
                "Order sent | window_id=%s beat=%s last_price=%s remaining=%.3f signal=%s order_id=%s",
                window_id,
                beat,
                last_price,
                remaining,
                signal.value,
                order_id,
            )
            return ExecutionResult(True, order_id, "Order submitted")

        return ExecutionResult(False, order_id, f"Order not accepted: {status}")
