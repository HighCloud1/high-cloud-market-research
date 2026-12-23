"""Illustrative cash-stock position sizing and portfolio risk calculations."""
from __future__ import annotations

import math
from dataclasses import dataclass
from decimal import Decimal, ROUND_FLOOR
from typing import Iterable


def _positive(**values: float) -> None:
    if any(not math.isfinite(v) or v <= 0 for v in values.values()):
        raise ValueError("positive finite values required: " + ", ".join(values))


def _nonnegative(**values: float) -> None:
    if any(not math.isfinite(v) or v < 0 for v in values.values()):
        raise ValueError("nonnegative finite values required: " + ", ".join(values))


@dataclass(frozen=True)
class PositionSize:
    shares: int
    capital_used: float
    planned_risk: float
    risk_budget: float
    risk_per_share: float


def position_size(account: float, risk_fraction: float, entry: float, stop: float,
                  *, estimated_roundtrip_cost_per_share: float = 0) -> PositionSize:
    """Cash-only long position, respecting capital and planned loss budgets.

    Uses fixed decimal arithmetic for whole-share rounding; gaps can exceed stops.
    """
    _positive(account=account, risk_fraction=risk_fraction, entry=entry, stop=stop)
    _nonnegative(estimated_roundtrip_cost_per_share=estimated_roundtrip_cost_per_share)
    if risk_fraction > 1 or stop >= entry:
        raise ValueError("risk_fraction must be <= 1 and stop must be below long entry")
    a, r, e, s, c = map(lambda v: Decimal(str(v)),
                        (account, risk_fraction, entry, stop, estimated_roundtrip_cost_per_share))
    budget = a * r
    loss = e - s + c
    # Conservatively reserve full estimated roundtrip costs with entry capital.
    shares = int(min(budget / loss, a / (e + c)).to_integral_value(rounding=ROUND_FLOOR))
    return PositionSize(shares, float(shares * (e + c)), float(shares * loss),
                        float(budget), float(loss))


def reward_to_risk(entry: float, stop: float, target: float, *, cost_per_share: float = 0) -> float:
    """Long-side planned net reward divided by planned loss, allowing negative reward."""
    _positive(entry=entry, stop=stop, target=target)
    _nonnegative(cost_per_share=cost_per_share)
    if not stop < entry < target:
        raise ValueError("long plan requires stop < entry < target")
    return (target - entry - cost_per_share) / (entry - stop + cost_per_share)


def max_drawdown(equity: Iterable[float]) -> float:
    """Largest peak-to-trough decline as a positive fraction (0 means no decline)."""
    peak = 0.0
    worst = 0.0
    seen = False
    for value in equity:
        _nonnegative(equity=value)
        if not seen and value <= 0:
            raise ValueError("initial equity must be positive")
        seen = True
        peak = max(peak, value)
        worst = max(worst, 1 - value / peak)
    if not seen:
        raise ValueError("equity curve must not be empty")
    return worst


def break_even_win_rate(avg_win: float, avg_loss: float, *, cost_per_trade: float = 0) -> float:
    """Required win fraction for positive/negative gross trades of fixed magnitudes."""
    _positive(avg_win=avg_win, avg_loss=avg_loss)
    _nonnegative(cost_per_trade=cost_per_trade)
    if cost_per_trade >= avg_win:
        raise ValueError("no positive net winning trade at the stated cost")
    return (avg_loss + cost_per_trade) / (avg_win + avg_loss)
