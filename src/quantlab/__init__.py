"""Research-first quantitative trading primitives."""

from .backtest import BacktestConfig, Backtester
from .strategy import MovingAverageCrossStrategy, CrossSectionalMomentum

__all__ = ["BacktestConfig", "Backtester", "MovingAverageCrossStrategy", "CrossSectionalMomentum"]
