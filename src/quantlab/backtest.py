from __future__ import annotations

from dataclasses import dataclass
import pandas as pd

from .data import validate_bars
from .portfolio import Fill, Portfolio
from .risk import RiskManager
from .strategy import Strategy


@dataclass
class BacktestConfig:
    initial_cash: float = 1_000_000
    commission_bps: float = 1.0
    spread_bps: float = 2.0
    max_participation: float = .10


@dataclass
class BacktestResult:
    equity: pd.Series
    weights: pd.DataFrame
    fills: list[Fill]

    def stats(self) -> dict[str, float]:
        r = self.equity.pct_change().dropna()
        years = len(r) / 252
        total = self.equity.iloc[-1] / self.equity.iloc[0] - 1
        peak = self.equity.cummax()
        drawdown = self.equity / peak - 1
        return {"total_return": total, "cagr": (1 + total) ** (1 / years) - 1 if years else 0, "annual_volatility": r.std() * 252 ** .5, "sharpe": r.mean() / r.std() * 252 ** .5 if r.std() else 0, "max_drawdown": drawdown.min(), "trades": len(self.fills)}


class Backtester:
    def __init__(self, config: BacktestConfig | None = None, risk: RiskManager | None = None):
        self.config, self.risk = config or BacktestConfig(), risk or RiskManager()

    def run(self, bars: dict[str, pd.DataFrame], strategy: Strategy) -> BacktestResult:
        bars = validate_bars(bars)
        symbols, index = list(bars), next(iter(bars.values())).index
        portfolio = Portfolio(self.config.initial_cash)
        equity, weights, daily_returns = [], [], []
        peak = self.config.initial_cash
        for i in range(1, len(index) - 1):
            date, next_date = index[i], index[i + 1]
            close = {s: float(bars[s].close.iloc[i]) for s in symbols}
            value = portfolio.equity(close); peak = max(peak, value)
            history = {s: b.iloc[: i + 1] for s, b in bars.items()}
            raw = strategy.target_weights(history)
            target = self.risk.apply(raw, pd.Series(daily_returns[-63:]), value, peak)
            # Signal at today's close, execute at next bar's open: prevents look-ahead bias.
            for s in symbols:
                desired_value = value * target.get(s, 0)
                next_open, volume = float(bars[s].open.iloc[i + 1]), float(bars[s].volume.iloc[i + 1])
                desired_qty = desired_value / next_open
                delta = desired_qty - portfolio.positions.get(s, 0)
                allowed = volume * self.config.max_participation
                qty = max(-allowed, min(allowed, delta))
                if abs(qty) < 1e-7:
                    continue
                impact = self.config.spread_bps / 20_000
                execution = next_open * (1 + impact if qty > 0 else 1 - impact)
                commission = abs(qty * execution) * self.config.commission_bps / 10_000
                portfolio.transact(Fill(next_date, s, qty, execution, commission))
            marks = {s: float(bars[s].close.iloc[i + 1]) for s in symbols}
            new_value = portfolio.equity(marks)
            daily_returns.append(new_value / value - 1 if value else 0)
            equity.append((next_date, new_value))
            weights.append((next_date, {s: q * marks[s] / new_value for s, q in portfolio.positions.items()}))
        equity_series = pd.Series(dict(equity), name="equity")
        weight_frame = pd.DataFrame([w for _, w in weights], index=[d for d, _ in weights]).fillna(0)
        return BacktestResult(equity_series, weight_frame, portfolio.fills)
