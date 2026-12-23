import tempfile
import unittest
from datetime import date
from pathlib import Path

from high_cloud_market_research.data import Bar, load_csv, validate_bars


class DataTests(unittest.TestCase):
    def load(self, content):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "sample.csv"
            path.write_text(content, encoding="utf-8")
            return load_csv(path)

    def test_csv(self):
        rows = self.load("date,open,high,low,close,volume\n2024-01-01,10,12,9,11,100\n")
        self.assertEqual(rows, (Bar(date(2024, 1, 1), 10, 12, 9, 11, 100),))

    def test_no_duplicate_or_reverse_dates(self):
        a = Bar(date(2024, 1, 1), 10, 12, 9, 11, 100)
        b = Bar(date(2024, 1, 2), 10, 12, 9, 11, 100)
        for rows in [(a, a), (b, a), ()]:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                validate_bars(rows)

    def test_bad_ohlcv(self):
        for prices in [(10, 9, 8, 11, 100), (10, 12, 11, 10, 100), (0, 12, 9, 11, 1),
                       (10, 12, 9, 11, -1), (10, float("nan"), 9, 11, 1)]:
            with self.subTest(prices=prices), self.assertRaises(ValueError):
                Bar(date(2024, 1, 1), *prices)

    def test_invalid_csv(self):
        header = "date,open,high,low,close,volume\n"
        for content in [
            header, "date,close\n2024-01-01,10\n",
            "date,open,high,low,close,volume,date\n",
            header + "20240101,10,12,9,11,100\n",
            header + "2024-01-01,10,12,9,11,100,34\n",
            header + "2024-01-01,10,12,9,11,\n",
            header + "2024-01-01,10,12,9,11\n",
        ]:
            with self.subTest(content=content), self.assertRaises(ValueError):
                self.load(content)
