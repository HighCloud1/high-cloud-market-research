import math
import unittest
from datetime import date, timedelta

from high_cloud_market_research.data import Bar
from high_cloud_market_research.indicators import atr, bollinger, ema, pct_return, relative_volume, rsi, sma


def bars():
    return tuple(Bar(date(2024, 1, 1) + timedelta(days=i), p, p+1, p-1, p, v)
                 for i, (p, v) in enumerate(zip([10, 12, 11, 15], [10, 20, 30, 50])))


class IndicatorTests(unittest.TestCase):
    def test_sma(self):
        self.assertEqual(sma([1, 2, 3, 4], 3), [None, None, 2, 3])

    def test_ema(self):
        result = ema([2, 4, 6, 10, 2], 3)
        self.assertEqual(result, [None, None, 4, 7, 4.5])

    def test_rsi_edges(self):
        self.assertEqual(rsi([1, 2, 3, 4], 2), [None, None, 100, 100])
        self.assertEqual(rsi([4, 3, 2, 1], 2), [None, None, 0, 0])
        self.assertEqual(rsi([4, 4, 4], 2), [None, None, 50])

    def test_rsi_wilder(self):
        result = rsi([1, 3, 2, 5], 2)
        self.assertAlmostEqual(result[2], 100 - 100 / 3)
        self.assertAlmostEqual(result[3], 100 - 100 / 9)

    def test_bollinger(self):
        low, middle, high = bollinger([1, 2, 3], 3)
        self.assertEqual(middle, [None, None, 2])
        self.assertAlmostEqual(low[-1], 2 - 2 * math.sqrt(2 / 3))
        self.assertAlmostEqual(high[-1], 2 + 2 * math.sqrt(2 / 3))

    def test_atr_gap(self):
        result = atr(bars(), 2)
        self.assertEqual(result, [None, 2.5, 2.25, 3.625])

    def test_relative_volume_excludes_current(self):
        self.assertEqual(relative_volume(bars(), 2), [None, None, 2, 2])

    def test_returns(self):
        result = pct_return([2, 3, 4, 5], 2)
        self.assertEqual(result[:2], [None, None])
        self.assertAlmostEqual(result[2], 1)
        self.assertAlmostEqual(result[3], 2 / 3)

    def test_warmup_short(self):
        self.assertEqual(ema([1, 2], 4), [None, None])
        self.assertEqual(rsi([1, 2], 4), [None, None])
        self.assertEqual(sma([], 4), [])

    def test_causal_prefix_invariance(self):
        x = [10, 13, 12, 16, 30]
        for indicator in (sma, ema, rsi, pct_return):
            self.assertEqual(indicator(x, 2)[:4], indicator(x[:4], 2))
        self.assertEqual(atr(bars(), 2)[:3], atr(bars()[:3], 2))
        self.assertEqual(relative_volume(bars(), 2)[:3], relative_volume(bars()[:3], 2))

    def test_invalid_inputs(self):
        for thunk in [lambda: sma([1], 0), lambda: rsi([float("inf")], 2),
                      lambda: bollinger([1], 1, -1), lambda: pct_return([0, 2])]:
            with self.assertRaises(ValueError):
                thunk()
