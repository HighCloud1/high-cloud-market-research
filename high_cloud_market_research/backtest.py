"""Auditable long/flat daily-bar simulator; no connectivity or order placement."""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable

from .data import Bar, validate_bars
from .indicators import sma
from .risk import max_drawdown


@dataclass(frozen=True)
class Fill:
    date: str
    signal_date: str
    side: str
    shares: int
    price: float
    commission: float


@dataclass(frozen=True)
class BacktestResult:
    initial_cash: float
    ending_equity: float
    ending_cash: float
    ending_shares: int
    total_return: float
    max_drawdown: float
    commission_paid: float
    estimated_slippage_paid: float
    fills: tuple[Fill, ...]
    equity: tuple[float, ...]


def moving_average_targets(bars: Iterable[Bar], fast: int = 10, slow: int = 30) -> tuple[bool | None, ...]:
    """Educational baseline only: long when fast SMA exceeds slow SMA, flat otherwise."""
    if type(fast) is not int or type(slow) is not int or not 0 < fast < slow:
        raise ValueError("moving average windows must be integers with 0 < fast < slow")
    rows = validate_bars(bars)
    close = [b.close for b in rows]
    return tuple(None if a is None or b is None else a > b
                 for a, b in zip(sma(close, fast), sma(close, slow)))


def run_backtest(bars: Iterable[Bar], targets: Iterable[bool | None], *,
                 initial_cash: float = 10000, allocation: float = 1,
                 commission: float = 0, slippage_bps: float = 5) -> BacktestResult:
    """Target at session close becomes eligible at *next* session open.

    True enters from flat with allocation of available cash; False exits all.
    None retains current position. No intraday orders, leverage, shorting,
    fractional shares, interest, distributions or forced final liquidation.
    """
    rows = validate_bars(bars)
    targets = tuple(targets)
    if len(rows) != len(targets) or any(t is not None and type(t) is not bool for t in targets):
        raise ValueError("targets must align with bars and contain bool or None")
    if not all(math.isfinite(v) for v in (initial_cash, allocation, commission, slippage_bps)):
        raise ValueError("backtest settings must be finite")
    if initial_cash <= 0 or not 0 < allocation <= 1 or commission < 0 or not 0 <= slippage_bps < 10000:
        raise ValueError("invalid initial cash, allocation, commission or slippage")
    cash = initial_cash
    shares = 0
    costs = 0.0
    slip = 0.0
    fills: list[Fill] = []
    curve: list[float] = [initial_cash]
    rate = slippage_bps / 10000
    for i, bar in enumerate(rows):
        target = targets[i-1] if i else None
        if target is True and shares == 0:
            price = bar.open * (1 + rate)
            count = max(0, math.floor((cash * allocation - commission) / price))
            # Floating arithmetic must never result in cash overspending.
            while count and count * price + commission > cash * allocation:
                count -= 1
            if count:
                cash -= count * price + commission
                shares = count
                costs += commission
                slip += count * (price - bar.open)
                fills.append(Fill(bar.date.isoformat(), rows[i-1].date.isoformat(), "BUY", count, price, commission))
        elif target is False and shares > 0:
            price = bar.open * (1 - rate)
            proceeds = shares * price - commission
            if cash + proceeds < 0:
                raise ValueError("exit commission exceeds available cash and proceeds")
            cash += proceeds
            costs += commission
            slip += shares * (bar.open - price)
            fills.append(Fill(bar.date.isoformat(), rows[i-1].date.isoformat(), "SELL", shares, price, commission))
            shares = 0
        curve.append(cash + shares * bar.close)
    return BacktestResult(initial_cash, curve[-1], cash, shares, curve[-1] / initial_cash - 1,
                          max_drawdown(curve), costs, slip, tuple(fills), tuple(curve))


def sma_backtest(bars: Iterable[Bar], fast: int = 10, slow: int = 30, **settings: float) -> BacktestResult:
    rows = validate_bars(bars)
    return run_backtest(rows, moving_average_targets(rows, fast, slow), **settings)
