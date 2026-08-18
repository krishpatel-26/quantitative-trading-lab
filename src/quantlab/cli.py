from __future__ import annotations

import argparse
import json
from pathlib import Path

from .backtest import Backtester
from .data import synthetic_ohlcv
from .strategy import CrossSectionalMomentum, MovingAverageCrossStrategy


def main() -> None:
    parser = argparse.ArgumentParser(prog="quantlab")
    sub = parser.add_subparsers(dest="command", required=True)
    demo = sub.add_parser("demo", help="run a synthetic research backtest")
    demo.add_argument("--symbols", nargs="+", default=["SPY", "QQQ", "IWM", "TLT"])
    demo.add_argument("--days", type=int, default=1000)
    demo.add_argument("--strategy", choices=["momentum", "macross"], default="momentum")
    demo.add_argument("--output", type=Path)
    args = parser.parse_args()
    bars = synthetic_ohlcv(args.symbols, args.days)
    strategy = CrossSectionalMomentum() if args.strategy == "momentum" else MovingAverageCrossStrategy()
    result = Backtester().run(bars, strategy)
    print(json.dumps(result.stats(), indent=2, default=float))
    if args.output:
        args.output.mkdir(parents=True, exist_ok=True)
        result.equity.to_csv(args.output / "equity.csv")
        result.weights.to_csv(args.output / "weights.csv")
        print(f"wrote research artifacts to {args.output}")


if __name__ == "__main__":
    main()
