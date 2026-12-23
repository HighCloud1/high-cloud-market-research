"""Generate fictional daily prices; not a real ticker, provider or history."""
import csv
import math
from datetime import date, timedelta
from pathlib import Path

path = Path(__file__).with_name("synthetic_daily.csv")
day = date(2024, 1, 1)
with path.open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow(("date", "open", "high", "low", "close", "volume"))
    previous = 20.0
    index = 0
    while index < 100:
        if day.weekday() < 5:
            opening = round(previous + 0.1 * math.cos(index * 0.8), 2)
            closing = round(20 + index * 0.04 + 2 * math.sin(index / 6), 2)
            high = round(max(opening, closing) + 0.3, 2)
            low = round(min(opening, closing) - 0.3, 2)
            writer.writerow((day, opening, high, low, closing, 100000 + index * 137 + (index % 9) * 17000))
            previous = closing
            index += 1
        day += timedelta(days=1)
