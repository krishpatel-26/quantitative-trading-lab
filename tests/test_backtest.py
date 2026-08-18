from quantlab.backtest import Backtester
from quantlab.data import synthetic_ohlcv, validate_bars
from quantlab.strategy import CrossSectionalMomentum


def test_synthetic_bars_validate_and_backtest():
    bars = validate_bars(synthetic_ohlcv(["AAA", "BBB", "CCC"], days=300))
    result = Backtester().run(bars, CrossSectionalMomentum(lookback=30, top_n=2))
    assert len(result.equity) > 200
    assert result.equity.gt(0).all()
    assert {"sharpe", "max_drawdown", "trades"} <= result.stats().keys()
