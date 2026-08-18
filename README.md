# QuantLab — Quantitative Trading Research Platform

QuantLab is a research-first, event-driven quantitative-trading laboratory. It is intentionally **not connected to a broker**: every run uses historical or synthetic data and produces auditable results before a strategy is ever considered for live use.

## What it includes

- Deterministic OHLCV data validation and synthetic-market generation
- Pluggable strategies (moving-average crossover and cross-sectional momentum)
- Event-driven backtester with next-bar execution, spread, fees, turnover and volume participation limits
- Risk overlays: volatility targeting, gross exposure limits, max positions, drawdown circuit breaker
- Portfolio accounting, equity curve, trade blotter and performance statistics
- Walk-forward train/test split helper and parameter-grid search
- CLI and tests

## Quick start

```bash
python -m venv .venv
.venv/bin/pip install -e . pytest
quantlab demo --symbols SPY QQQ IWM --days 1000
pytest
```

On Windows, activate with `.venv\\Scripts\\Activate.ps1`.

## Architecture

```text
Market data → strategy signals → risk overlay → execution simulator → portfolio ledger
                                   │                     │
                              constraints          costs / fills
                                   └──────→ performance report ←──────┘
```

## Safety and limitations

This is educational research software—not investment advice. Backtest results can be distorted by survivorship bias, corporate actions, data errors, overfitting, look-ahead bias and unmodelled liquidity. Never deploy capital solely from these results.
