"""Causal technical indicators; unavailable warm-up values are None."""
from __future__ import annotations

import math
from statistics import fmean, pstdev
from typing import Iterable

from .data import Bar, validate_bars

Series = list[float | None]


def _period(period: int) -> None:
    if type(period) is not int or period < 1:
        raise ValueError("period must be a positive integer")


def _values(values: Iterable[float]) -> list[float]:
    result = list(values)
    if not all(math.isfinite(v) for v in result):
        raise ValueError("values must be finite")
    return result


def sma(values: Iterable[float], period: int) -> Series:
    _period(period)
    x = _values(values)
    return [None if i + 1 < period else fmean(x[i-period+1:i+1]) for i in range(len(x))]


def _smooth(values: list[float], period: int, alpha: float) -> Series:
    result: Series = [None] * min(period - 1, len(values))
    if len(values) < period:
        return result
    previous = fmean(values[:period])
    result.append(previous)
    for v in values[period:]:
        previous = alpha * v + (1 - alpha) * previous
        result.append(previous)
    return result


def ema(values: Iterable[float], period: int) -> Series:
    """EMA initialized with the first full period's simple moving average."""
    _period(period)
    return _smooth(_values(values), period, 2 / (period + 1))


def rsi(values: Iterable[float], period: int = 14) -> Series:
    """Wilder RSI: no changes => 50; gains only => 100; losses only => 0."""
    _period(period)
    x = _values(values)
    if not x:
        return []
    changes = [b - a for a, b in zip(x, x[1:])]
    gains = _smooth([max(d, 0) for d in changes], period, 1 / period)
    losses = _smooth([max(-d, 0) for d in changes], period, 1 / period)
    result: Series = [None]
    for gain, loss in zip(gains, losses):
        if gain is None or loss is None:
            result.append(None)
        elif gain == loss == 0:
            result.append(50.0)
        elif loss == 0:
            result.append(100.0)
        else:
            result.append(100 - 100 / (1 + gain / loss))
    return result


def bollinger(values: Iterable[float], period: int = 20, deviations: float = 2) -> tuple[Series, Series, Series]:
    """Return (lower, middle, upper) using population standard deviation."""
    _period(period)
    if not math.isfinite(deviations) or deviations < 0:
        raise ValueError("deviations must be finite and nonnegative")
    x = _values(values)
    middle = sma(x, period)
    offsets = [None if i + 1 < period else deviations * pstdev(x[i-period+1:i+1]) for i in range(len(x))]
    lower = [None if m is None or d is None else m - d for m, d in zip(middle, offsets)]
    upper = [None if m is None or d is None else m + d for m, d in zip(middle, offsets)]
    return lower, middle, upper


def atr(bars: Iterable[Bar], period: int = 14) -> Series:
    """Wilder Average True Range; first bar's true range is high-low."""
    _period(period)
    rows = validate_bars(bars)
    ranges = [rows[0].high - rows[0].low]
    for previous, current in zip(rows, rows[1:]):
        ranges.append(max(current.high - current.low, abs(current.high - previous.close), abs(current.low - previous.close)))
    return _smooth(ranges, period, 1 / period)


def relative_volume(bars: Iterable[Bar], period: int = 20) -> Series:
    """Current volume divided by the *previous* period's mean; zero mean => None."""
    _period(period)
    rows = validate_bars(bars)
    volume = [b.volume for b in rows]
    result: Series = [None] * min(period, len(rows))
    for i in range(period, len(rows)):
        baseline = fmean(volume[i-period:i])
        result.append(volume[i] / baseline if baseline > 0 else None)
    return result


def pct_return(values: Iterable[float], period: int = 1) -> Series:
    """Fractional price changes; positive base required."""
    _period(period)
    x = _values(values)
    if any(v <= 0 for v in x):
        raise ValueError("prices must be positive")
    return [None if i < period else x[i] / x[i-period] - 1 for i in range(len(x))]
