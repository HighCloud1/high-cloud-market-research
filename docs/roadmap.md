# Maintainer roadmap

The first release is a reproducible, no-credentials reference toolkit. It intentionally avoids trading integrations. Planned items are proposals, not promised features.

Good first contributions:

- Add hand-calculated fixtures for edge cases (flat prices, sharp gaps, short histories, zero volume).
- Add more documented, broadly used indicators with deterministic tests, such as rolling volatility and rate of change.
- Improve machine-readable error diagnostics and CSV schema guidance.
- Add accessible examples of walk-forward splits, parameter sensitivity and cost modeling with synthetic data.
- Improve packaging verification across Python versions and operating systems.

Larger proposals:

- Multi-instrument historical analysis with explicit time alignment and cash accounting.
- A data adapter interface supporting local user-supplied bars and clear provenance, with fixtures and no automatic downloads.
- Benchmarks for large local files, improved numerical precision and optional visualization.

Contributors should open an issue describing the problem, expected behavior, formulas and data assumptions before introducing a major extension. Performance claims require reproducible benchmarks and meaningful limitations. No private strategy code, live order functionality, market data secrets or redistributable-history claims are in scope.
