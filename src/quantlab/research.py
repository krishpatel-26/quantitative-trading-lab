from __future__ import annotations

from itertools import product
import pandas as pd


def walk_forward_slices(index: pd.DatetimeIndex, train_days: int = 504, test_days: int = 126, step_days: int = 126):
    """Yield non-overlapping out-of-sample windows after rolling training windows."""
    for start in range(0, len(index) - train_days - test_days + 1, step_days):
        yield index[start:start + train_days], index[start + train_days:start + train_days + test_days]


def parameter_grid(grid: dict[str, list]) -> list[dict]:
    keys = list(grid)
    return [dict(zip(keys, values)) for values in product(*(grid[k] for k in keys))]


def summarize_trials(trials: list[dict]) -> pd.DataFrame:
    frame = pd.DataFrame(trials)
    return frame.sort_values("sharpe", ascending=False).reset_index(drop=True) if not frame.empty else frame
