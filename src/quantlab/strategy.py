from __future__ import annotations

from abc import ABC, abstractmethod
import pandas as pd


class Strategy(ABC):
    @abstractmethod
    def target_weights(self, history: dict[str, pd.DataFrame]) -> dict[str, float]: ...


class MovingAverageCrossStrategy(Strategy):
    def __init__(self, fast: int = 20, slow: int = 80, allocation: float = 0.95):
        if fast >= slow or fast < 2:
            raise ValueError("require 2 <= fast < slow")
        self.fast, self.slow, self.allocation = fast, slow, allocation

    def target_weights(self, history: dict[str, pd.DataFrame]) -> dict[str, float]:
        scores = {}
        for symbol, bars in history.items():
            if len(bars) < self.slow:
                continue
            close = bars.close
            if close.iloc[-1] > close.rolling(self.fast).mean().iloc[-1] > close.rolling(self.slow).mean().iloc[-1]:
                scores[symbol] = 1.0
        return {s: self.allocation / len(scores) for s in scores} if scores else {}


class CrossSectionalMomentum(Strategy):
    def __init__(self, lookback: int = 126, top_n: int = 3):
        self.lookback, self.top_n = lookback, top_n

    def target_weights(self, history: dict[str, pd.DataFrame]) -> dict[str, float]:
        ranked = []
        for symbol, bars in history.items():
            if len(bars) > self.lookback:
                ret = bars.close.iloc[-1] / bars.close.iloc[-self.lookback] - 1
                ranked.append((symbol, ret))
        winners = [s for s, r in sorted(ranked, key=lambda x: x[1], reverse=True)[: self.top_n] if r > 0]
        return {s: 1 / len(winners) for s in winners} if winners else {}
