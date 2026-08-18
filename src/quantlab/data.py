from __future__ import annotations

import numpy as np
import pandas as pd

REQUIRED_COLUMNS = {"open", "high", "low", "close", "volume"}


def validate_bars(bars: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Normalize a symbol->OHLCV map and reject invalid or misaligned input."""
    if not bars:
        raise ValueError("at least one symbol is required")
    cleaned: dict[str, pd.DataFrame] = {}
    for symbol, frame in bars.items():
        missing = REQUIRED_COLUMNS - set(frame.columns)
        if missing:
            raise ValueError(f"{symbol}: missing columns {sorted(missing)}")
        item = frame.copy().sort_index()
        if not isinstance(item.index, pd.DatetimeIndex) or item.index.has_duplicates:
            raise ValueError(f"{symbol}: index must be unique DatetimeIndex")
        if (item[list(REQUIRED_COLUMNS)] <= 0).any().any() or (item.high < item.low).any():
            raise ValueError(f"{symbol}: prices and volume must be positive; high >= low")
        cleaned[symbol] = item.astype(float)
    common = None
    for item in cleaned.values():
        common = item.index if common is None else common.intersection(item.index)
    if common is None or len(common) < 3:
        raise ValueError("symbols need at least three common bars")
    return {symbol: frame.loc[common] for symbol, frame in cleaned.items()}


def synthetic_ohlcv(symbols: list[str], days: int = 756, seed: int = 7) -> dict[str, pd.DataFrame]:
    """Create correlated synthetic daily bars for demonstrations and unit tests."""
    if not symbols or days < 30:
        raise ValueError("provide symbols and at least 30 days")
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2020-01-02", periods=days)
    market = rng.normal(0.00025, 0.011, days)
    output = {}
    for n, symbol in enumerate(symbols):
        beta = 0.65 + 0.15 * (n % 3)
        returns = beta * market + rng.normal(0.0001, 0.008 + n * 0.001, days)
        close = 100 * np.exp(np.cumsum(returns))
        open_ = close * np.exp(rng.normal(0, 0.002, days))
        high = np.maximum(open_, close) * (1 + rng.uniform(0.001, 0.012, days))
        low = np.minimum(open_, close) * (1 - rng.uniform(0.001, 0.012, days))
        volume = rng.integers(800_000, 8_000_000, days)
        output[symbol] = pd.DataFrame({"open": open_, "high": high, "low": low, "close": close, "volume": volume}, index=dates)
    return output
