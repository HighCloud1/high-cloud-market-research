# High Cloud Market Research

A small, offline-friendly Python toolbox for understanding stock-market data, testing transparent research hypotheses, and calculating hypothetical trade risk. It is meant for learners and independent researchers who want reproducible results without a broker account or API key.

**Research only, not financial advice.** This software does not send orders, connect to brokerage accounts, offer trade recommendations or predict profits. All examples use fictional data. Backtests do not establish future performance.

## What it does

- Reads a daily OHLCV CSV (date, open, high, low, close, volume), rejecting malformed prices, missing fields and out-of-order or duplicate sessions.
- Calculates SMA, EMA, Wilder RSI, Bollinger Bands, Wilder ATR, relative volume and historical price returns.
- Simulates a generic, educational long/flat moving-average baseline with whole shares, cash limits, next-session-open fills, fixed commissions and slippage; returns fills and an equity curve.
- Calculates hypothetical long-stock position size, fee-adjusted reward/risk, max drawdown, and break-even win rate.

## Quick start

Use Python 3.10 or newer. No runtime dependencies or credentials are required. From the project directory:

```sh
python -m unittest discover -s tests -v
python -m high_cloud_market_research indicators examples/synthetic_daily.csv --period 14
python -m high_cloud_market_research backtest examples/synthetic_daily.csv --fast 5 --slow 15 --cash 10000 --commission 1 --slippage-bps 10
python -m high_cloud_market_research risk --account 10000 --risk-percent 1 --entry 50 --stop 48 --target 56
```

The risk example returns 50 shares, $2,500 of entry capital, $100 planned loss, and 3:1 reward/risk before costs. A stop is a hypothetical price, not a guarantee; gaps and illiquidity can increase losses.

Optionally install locally using `python -m pip install .` (requires suitable setuptools and wheel/build tooling); then the equivalent command is `high-cloud-market-research`. The module entry point above is the dependency-free path.

## Your own data

The CSV must describe one instrument, with dates in chronological order and prices on a consistent adjustment basis:

```csv
date,open,high,low,close,volume
2024-01-02,10,10.4,9.8,10.1,120000
2024-01-03,10.2,10.6,10.0,10.5,150000
```

The loader does not fill dates, normalize splits or dividends, or enforce an exchange calendar. Use market data only if you have permission; don't upload proprietary data or credentials to issues. Files in the example directory are generated deterministically and intentionally contain fictional prices and weekday dates rather than a real trading calendar. To reproduce them run `python examples/generate_sample.py`.

## Python API

```python
from high_cloud_market_research.data import load_csv
from high_cloud_market_research.indicators import rsi, relative_volume
from high_cloud_market_research.backtest import sma_backtest
from high_cloud_market_research.risk import position_size, max_drawdown

bars = load_csv("examples/synthetic_daily.csv")
momentum = rsi([b.close for b in bars], 14)
volume_ratio = relative_volume(bars, 20)
result = sma_backtest(bars, fast=5, slow=15, commission=1, slippage_bps=10)
print(result.total_return, max_drawdown(result.equity))
print(position_size(10_000, 0.01, 50, 48))
```

CLI indicator output is CSV; early, unavailable indicator values are empty. Backtest and risk output are JSON. Returns and drawdown are **fractions** (e.g. 0.10 is 10%). CLI risk percentages use whole percentage units (e.g. 1 means 1%); the Python `position_size` function accepts a fraction (0.01).

## Why a transparent baseline?

The moving-average example illustrates timing and trading-cost assumptions, not an optimized investment strategy. Signals are calculated using data through the current close and only filled at the next available open. There is no same-bar hindsight. The simulator is deliberately limited: one stock, no leverage or shorting, no partial fills, dividends, splits, taxes, borrow costs or live liquidity checks. A terminal open position is marked at the last close, not assumed sold. Users supplying custom targets are responsible for ensuring signals depend only on past and current information.

See [methodology](docs/methodology.md) for formulas and data assumptions, [contributing](CONTRIBUTING.md), [security](SECURITY.md), and the [roadmap](docs/roadmap.md).

## License

[MIT](LICENSE).
