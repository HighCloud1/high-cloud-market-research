import csv
import io
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CLITests(unittest.TestCase):
    def command(self, *args):
        return subprocess.run([sys.executable, "-m", "high_cloud_market_research", *args],
                              cwd=ROOT, capture_output=True, text=True)

    def test_indicator_csv(self):
        result = self.command("indicators", "examples/synthetic_daily.csv", "--period", "5")
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = list(csv.DictReader(io.StringIO(result.stdout)))
        self.assertEqual(len(rows), 100)
        self.assertEqual(rows[0]["rsi"], "")
        self.assertTrue(rows[-1]["rsi"])

    def test_backtest_json(self):
        result = self.command("backtest", "examples/synthetic_daily.csv", "--fast", "5", "--slow", "10")
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(len(data["equity"]), 101)
        self.assertGreater(len(data["fills"]), 0)
        self.assertTrue(all(f["signal_date"] < f["date"] for f in data["fills"]))

    def test_risk_json(self):
        result = self.command("risk", "--account", "10000", "--risk-percent", "1",
                              "--entry", "50", "--stop", "48", "--target", "56")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["shares"], 50)
        self.assertEqual(json.loads(result.stdout)["reward_to_risk"], 3)

    def test_invalid_exit(self):
        result = self.command("indicators", "no-such-file.csv")
        self.assertEqual(result.returncode, 2)
        self.assertIn("error:", result.stderr)
        self.assertEqual(result.stdout, "")
