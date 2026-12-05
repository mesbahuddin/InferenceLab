All done. Changes:

- **telemetry/parse.py**
  - Regex now accepts signed numbers with optional decimals and exponents: `[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?` — so `-1.5e-3`, `2E+4`, etc. parse.
  - `parse_lines()` skips blank lines and non-parsing lines, returning `(records, skipped)` where `skipped` counts non-blank skipped lines.
- **telemetry/stats.py** — p95 is now the nearest-rank 95th percentile: `v[ceil(0.95 * n) - 1]`.
- **telemetry/cli.py** — unpacks `(records, skipped)` and prints `skipped N` as its last line.
- **tests/test_telemetry.py** — added tests for negative/exponent parsing, nearest-rank p95, and skip behavior; also added `tests/__init__.py` so `unittest discover -s tests -t .` works.

All 5 tests pass, and the CLI was smoke-tested (prints summary lines then `skipped 1`).