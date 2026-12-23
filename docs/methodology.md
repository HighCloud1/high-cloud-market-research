# Methodology and limitations

This project works on daily, single-symbol stock OHLCV data. A row's open, high, low, close and volume must be finite; prices positive; volume nonnegative. High and low must contain open and close. Dates must be unique and strictly ascending; absent dates are not interpolated.

## Indicator conventions

| Function | Definition | First usable row (zero-based) |
| --- | --- | --- |
| SMA | Arithmetic mean over trailing N observations | N−1 |
| EMA | Seed with first N-observation SMA; alpha = 2/(N+1) | N−1 |
| RSI | Wilder-smoothed positive and negative changes; alpha = 1/N | N |
| Bollinger | SMA ± k × population standard deviation | N−1 |
| ATR | Wilder-smoothed true range; first bar range high−low | N−1 |
| Relative volume | Current volume / previous N observations' mean volume | N |
| Percent return | Current price / N-observation-ago price − 1 | N |

RSI returns 50 when both average gain and loss are zero; 100 when loss is zero but gain is positive. Relative volume is unavailable when prior mean is zero. ATR uses max(high−low, |high−previous close|, |low−previous close|). Missing warm-up values use Python None / blank CSV.

## Backtest

- Baseline target is long when fast SMA > slow SMA, otherwise flat. The warm-up target is None; neither strategy nor parameter choices are claims of alpha.
- Target decided at close t may execute at the next available open t+1. Custom targets are aligned with bars, but the caller is responsible for causal generation.
- A buy uses open × (1 + slippage_bps / 10000); a sale uses open × (1 − slippage_bps / 10000). A fixed commission applies to each executed side; slippage is already in fill price and is not deducted again.
- At entry, whole shares are limited by allocation × available cash net of commission. While long, repeated True targets keep the position unchanged; False sells all. None retains the current position. No shorting, leverage, rebalancing or fractional shares.
- Equity starts at starting cash, then records cash plus shares × close after each session; total return = terminal equity / initial cash − 1. Maximum drawdown is largest fraction below a previous equity peak.
- Final positions remain open and marked at last close; fees for an unexecuted exit are not included. No hypothetical final-day liquidation.
- This simulator assumes next-open fills independent of size and volume. No spreads beyond modeled slippage, no market impact, partial fills, order queues, trading halts, cash interest, taxes, split adjustments, dividends or corporate actions. Sparse bars may hide risk. Precision is floating-point, not a settlement ledger.

Never optimize a rule on the entire dataset then describe its same-sample returns as out-of-sample. Choose parameters using a training subset, preserve a later untouched test period, and stress-test costs and gaps. A single-symbol backtest ignores survivorship and selection biases. Live results can diverge significantly.

## Position sizing

A hypothetical cash long position budget is account × risk fraction. Planned per-share loss = entry − stop + estimated roundtrip cost. Whole shares = floor(min(risk budget / per-share loss, account / (entry + estimated roundtrip cost))). This conservatively reserves estimated fees. Gap, execution and liquidity risk remain. Reward/risk = (target − entry − cost) / (entry − stop + cost). Break-even win fraction = (average gross loss + cost per trade)/(average gross win + average gross loss), assuming fixed magnitudes.

Risk and return calculations are historical or scenario-based. None of them indicate that a trade should occur.
