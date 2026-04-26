from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from .config import settings


class Signal(str, Enum):
    UP = "UP"
    DOWN = "DOWN"
    SKIP = "SKIP"


@dataclass(frozen=True)
class StrategyDecision:
    signal: Signal
    reason: str


class StrategySniper:
    def evaluate(self, *, beat_price: float, last_price: float, remaining_sec: float) -> StrategyDecision:
        if not (settings.entry_min_sec <= remaining_sec <= settings.entry_max_sec):
            return StrategyDecision(Signal.SKIP, "F1 time check failed")

        if last_price > beat_price + settings.beat_distance_usd:
            return StrategyDecision(Signal.UP, "F2 beat distance UP")
        if last_price < beat_price - settings.beat_distance_usd:
            return StrategyDecision(Signal.DOWN, "F2 beat distance DOWN")

        return StrategyDecision(Signal.SKIP, "F2 beat distance not reached")
