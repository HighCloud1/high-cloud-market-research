import unittest
from datetime import date, timedelta

from high_cloud_market_research.backtest import moving_average_targets, run_backtest, sma_backtest
from high_cloud_market_research.data import Bar


def bars():
    prices = [(10, 10), (12, 13), (15, 16), (14, 14), (9, 9)]
    return tuple(Bar(date(2024, 1, 1) + timedelta(days=i), o, max(o, c)+1, min(o, c)-1, c, 100)
                 for i, (o, c) in enumerate(prices))


class BacktestTests(unittest.TestCase):
    def test_signal_executes_next_open(self):
        result = run_backtest(bars(), [True, None, False, None, True], initial_cash=100, slippage_bps=0)
        self.assertEqual([(f.signal_date, f.date, f.side, f.shares, f.price) for f in result.fills],
                         [("2024-01-01", "2024-01-02", "BUY", 8, 12), ("2024-01-03", "2024-01-04", "SELL", 8, 14)])
        self.assertEqual(result.ending_equity, 116)
        self.assertEqual(result.ending_shares, 0)
        self.assertAlmostEqual(result.total_return, 0.16)

    def test_costs_on_both_sides(self):
        result = run_backtest(bars(), [True, None, False, False, False], initial_cash=100,
                              commission=1, slippage_bps=100)
        self.assertEqual(len(result.fills), 2)
        self.assertEqual(result.commission_paid, 2)
        self.assertEqual(result.fills[0].shares, 8)
        self.assertAlmostEqual(result.fills[0].price, 12.12)
        self.assertAlmostEqual(result.fills[1].price, 13.86)
        self.assertAlmostEqual(result.estimated_slippage_paid, 2.08)
        self.assertAlmostEqual(result.ending_cash, 111.92)

    def test_marks_open_position(self):
        result = run_backtest(bars()[:2], [True, False], initial_cash=100, slippage_bps=0)
        self.assertEqual(result.ending_shares, 8)
        self.assertEqual(result.ending_equity, 108)
        self.assertEqual(result.equity, (100, 100, 108))

    def test_allocation_and_nan(self):
        result = run_backtest(bars()[:2], [True, None], initial_cash=100, allocation=0.5, slippage_bps=0)
        self.assertEqual(result.ending_shares, 4)
        for settings in [{"initial_cash": -1}, {"commission": float("nan")}, {"slippage_bps": 10000}, {"allocation": 2}]:
            with self.assertRaises(ValueError):
                run_backtest(bars(), [None]*5, **settings)

    def test_no_signal_and_no_affordable_shares(self):
        result = run_backtest(bars(), [None]*5)
        self.assertEqual(result.fills, ())
        result = run_backtest(bars(), [True]*5, initial_cash=3, commission=1)
        self.assertEqual(result.fills, ())
        self.assertEqual(result.ending_equity, 3)

    def test_bad_targets_and_period(self):
        for targets in [[True], [1]*5]:
            with self.assertRaises(ValueError):
                run_backtest(bars(), targets)
        with self.assertRaises(ValueError):
            moving_average_targets(bars(), 4, 3)

    def test_baseline_and_causality(self):
        targets = moving_average_targets(bars(), 1, 2)
        self.assertEqual(targets, (None, True, True, False, False))
        self.assertEqual(targets[:3], moving_average_targets(bars()[:3], 1, 2))
        result = sma_backtest(bars(), 1, 2, initial_cash=100, slippage_bps=0)
        shorter = sma_backtest(bars()[:3], 1, 2, initial_cash=100, slippage_bps=0)
        self.assertEqual(result.equity[:4], shorter.equity)
        self.assertEqual(result.fills[0], shorter.fills[0])
