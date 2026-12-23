# Contributing

Issues and improvements that make educational market research clearer, more reproducible or more accessible are welcome.

1. Describe the problem and expected behavior, including calculation conventions or a small synthetic reproducer.
2. Keep changes scoped to one problem. Avoid optional dependencies unless discussed first.
3. Add deterministic tests and documentation for every new calculation or feature.
4. Run:

```sh
python -m unittest discover -s tests -v
python -m high_cloud_market_research indicators examples/synthetic_daily.csv --period 14
python -m high_cloud_market_research backtest examples/synthetic_daily.csv
python -m high_cloud_market_research risk --account 10000 --risk-percent 1 --entry 50 --stop 48
```

Use synthetic data or data you have permission to redistribute. Do not include another person's proprietary code, broker credentials, real account data or trading history. Contributions are made under the project's MIT license; you must have the rights to contribute the code.

Keep discussions respectful, specific and constructive. Harassment, impersonation and disclosure of private information are not acceptable.
