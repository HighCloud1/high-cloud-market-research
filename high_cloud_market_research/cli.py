"""Command line entry points; stdout is machine readable, errors use stderr."""
from __future__ import annotations

import argparse
import csv
import json
import sys
from dataclasses import asdict

from .backtest import sma_backtest
from .data import load_csv
from .indicators import atr, bollinger, ema, pct_return, relative_volume, rsi, sma
from .risk import position_size, reward_to_risk


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="high-cloud-market-research",
                                     description="Offline educational stock research")
    sub = parser.add_subparsers(dest="command", required=True)
    indicator = sub.add_parser("indicators", help="Emit a CSV of per-session indicators")
    indicator.add_argument("csv")
    indicator.add_argument("--period", type=int, default=14)
    test = sub.add_parser("backtest", help="Simulate a generic long/flat SMA baseline")
    test.add_argument("csv")
    test.add_argument("--fast", type=int, default=10)
    test.add_argument("--slow", type=int, default=30)
    test.add_argument("--cash", type=float, default=10000)
    test.add_argument("--allocation", type=float, default=1)
    test.add_argument("--commission", type=float, default=0)
    test.add_argument("--slippage-bps", type=float, default=5)
    risk = sub.add_parser("risk", help="Size an illustrative long-stock position")
    risk.add_argument("--account", required=True, type=float)
    risk.add_argument("--risk-percent", required=True, type=float)
    risk.add_argument("--entry", required=True, type=float)
    risk.add_argument("--stop", required=True, type=float)
    risk.add_argument("--target", type=float)
    risk.add_argument("--roundtrip-cost", type=float, default=0, help="Estimated cost per share")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "indicators":
            rows = load_csv(args.csv)
            close = [b.close for b in rows]
            lo, mid, hi = bollinger(close, args.period)
            columns = (sma(close, args.period), ema(close, args.period), rsi(close, args.period),
                       lo, mid, hi, atr(rows, args.period), relative_volume(rows, args.period), pct_return(close))
            writer = csv.writer(sys.stdout, lineterminator="\n")
            writer.writerow(("date", "close", "sma", "ema", "rsi", "bb_lower", "bb_mid", "bb_upper", "atr", "relative_volume", "daily_return"))
            for bar, values in zip(rows, zip(*columns)):
                writer.writerow((bar.date.isoformat(), bar.close, *values))
        elif args.command == "backtest":
            result = sma_backtest(load_csv(args.csv), args.fast, args.slow, initial_cash=args.cash,
                                  allocation=args.allocation, commission=args.commission,
                                  slippage_bps=args.slippage_bps)
            print(json.dumps(asdict(result), indent=2, allow_nan=False))
        else:
            data = asdict(position_size(args.account, args.risk_percent / 100, args.entry, args.stop,
                                        estimated_roundtrip_cost_per_share=args.roundtrip_cost))
            if args.target is not None:
                data["reward_to_risk"] = reward_to_risk(args.entry, args.stop, args.target, cost_per_share=args.roundtrip_cost)
            print(json.dumps(data, indent=2, allow_nan=False))
        return 0
    except (ValueError, OSError, ArithmeticError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
