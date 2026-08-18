from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Fill:
    date: object
    symbol: str
    quantity: float
    price: float
    commission: float


@dataclass
class Portfolio:
    cash: float
    positions: dict[str, float] = field(default_factory=dict)
    fills: list[Fill] = field(default_factory=list)

    def equity(self, prices: dict[str, float]) -> float:
        return self.cash + sum(q * prices.get(s, 0) for s, q in self.positions.items())

    def transact(self, fill: Fill) -> None:
        self.cash -= fill.quantity * fill.price + fill.commission
        self.positions[fill.symbol] = self.positions.get(fill.symbol, 0) + fill.quantity
        if abs(self.positions[fill.symbol]) < 1e-9:
            del self.positions[fill.symbol]
        self.fills.append(fill)
