import unittest
from high_cloud_market_research.risk import break_even_win_rate, max_drawdown, position_size, reward_to_risk


class RiskTests(unittest.TestCase):
    def test_position_size_risk_limited(self):
        size = position_size(10000, 0.01, 50, 48)
        self.assertEqual(size.shares, 50)
        self.assertEqual(size.planned_risk, 100)
        self.assertEqual(size.capital_used, 2500)

    def test_position_size_cash_limited(self):
        self.assertEqual(position_size(100, 1, 20, 19).shares, 5)

    def test_position_size_decimal_rounding(self):
        self.assertEqual(position_size(1, 0.3, 0.3, 0.1, estimated_roundtrip_cost_per_share=0.1).shares, 1)
        self.assertEqual(position_size(10, 0.001, 10, 5).shares, 0)

    def test_reward_cost(self):
        self.assertAlmostEqual(reward_to_risk(10, 9, 13, cost_per_share=0.5), 2.5/1.5)

    def test_drawdown(self):
        self.assertAlmostEqual(max_drawdown([100, 120, 90, 110, 130, 100]), 0.25)
        self.assertEqual(max_drawdown([100, 110]), 0)
        self.assertEqual(max_drawdown([100, 0]), 1)

    def test_break_even(self):
        self.assertAlmostEqual(break_even_win_rate(3, 1), 0.25)
        self.assertAlmostEqual(break_even_win_rate(3, 1, cost_per_trade=0.2), 0.3)

    def test_invalid(self):
        for thunk in [lambda: position_size(100, 1.1, 10, 9), lambda: position_size(100, 0.1, 10, 10),
                      lambda: position_size(float("inf"), 0.1, 10, 9), lambda: reward_to_risk(10, 9, 8),
                      lambda: max_drawdown([]), lambda: max_drawdown([0, 1]),
                      lambda: break_even_win_rate(3, 1, cost_per_trade=3)]:
            with self.assertRaises(ValueError):
                thunk()
