"""Strict daily OHLCV CSV ingestion with no implicit data cleaning."""
from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Iterable

FIELDS = ("date", "open", "high", "low", "close", "volume")


@dataclass(frozen=True)
class Bar:
    date: date
    open: float
    high: float
    low: float
    close: float
    volume: float

    def __post_init__(self) -> None:
        if type(self.date) is not date:
            raise ValueError("date must be a datetime.date")
        numbers = (self.open, self.high, self.low, self.close, self.volume)
        if not all(math.isfinite(n) for n in numbers):
            raise ValueError("OHLCV values must be finite")
        if min(numbers[:4]) <= 0 or self.volume < 0:
            raise ValueError("prices must be positive; volume cannot be negative")
        if self.high < max(self.open, self.low, self.close) or self.low > min(self.open, self.high, self.close):
            raise ValueError("high/low must contain the open and close")


def validate_bars(bars: Iterable[Bar]) -> tuple[Bar, ...]:
    """Require nonempty, strictly increasing session dates."""
    rows = tuple(bars)
    if not rows:
        raise ValueError("at least one daily bar is required")
    if any(not isinstance(b, Bar) for b in rows):
        raise ValueError("expected Bar instances")
    if any(a.date >= b.date for a, b in zip(rows, rows[1:])):
        raise ValueError("dates must be strictly increasing; no duplicate sessions")
    return rows


def load_csv(path: str | Path) -> tuple[Bar, ...]:
    """Read one instrument's daily bars. Columns must be lowercase OHLCV."""
    rows: list[Bar] = []
    with Path(path).open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None or len(reader.fieldnames) != len(set(reader.fieldnames)):
            raise ValueError("CSV header is missing or has duplicate fields")
        if not set(FIELDS).issubset(reader.fieldnames):
            raise ValueError("required CSV columns: " + ", ".join(FIELDS))
        for row in reader:
            try:
                if None in row or any(row[f] is None or not row[f].strip() for f in FIELDS):
                    raise ValueError("missing or extra fields")
                day = date.fromisoformat(row["date"])
                if row["date"] != day.isoformat():
                    raise ValueError("date must use YYYY-MM-DD")
                rows.append(Bar(day, *(float(row[f]) for f in FIELDS[1:])))
            except (ValueError, TypeError) as exc:
                raise ValueError(f"CSV line {reader.line_num}: {exc}") from exc
    return validate_bars(rows)
