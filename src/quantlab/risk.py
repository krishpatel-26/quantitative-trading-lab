from __future__ import annotations

import pandas as pd


class RiskManager:
    def __init__(self, target_volatility: float = .15, max_gross_exposure: float = 1.5, max_positions: int = 8, drawdown_stop: float = .20):
        self.target_volatility = target_volatility
        self.max_gross_exposure = max_gross_exposure
        self.max_positions = max_positions
        self.drawdown_stop = drawdown_stop

    def apply(self, targets: dict[str, float], returns: pd.Series, current_equity: float, peak_equity: float) -> dict[str, float]:
        if peak_equity and 1 - current_equity / peak_equity >= self.drawdown_stop:
            return {}
        selected = dict(sorted(targets.items(), key=lambda x: abs(x[1]), reverse=True)[:self.max_positions])
        gross = sum(abs(v) for v in selected.values())
        if gross == 0:
            return {}
        realized = returns.std() * (252 ** .5) if len(returns) > 20 else self.target_volatility
        scale = min(self.target_volatility / max(realized, .01), self.max_gross_exposure / gross)
        return {symbol: weight * scale for symbol, weight in selected.items()}
