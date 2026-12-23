# Repository guidance

- Keep this repository self-contained and educational, with zero runtime dependencies.
- Never add credentials, broker access, order execution, proprietary strategies or private histories.
- Use synthetic fixtures. Explain indicator conventions, warm-up, assumptions and limitations.
- Signals at a close cannot fill until the next session's open. Test causal prefix invariance and fees on both sides.
- Run `python -m unittest discover -s tests -v` and the README CLI quick-start commands before finishing changes.
- Use the MIT license and ensure contributions are redistributable.
