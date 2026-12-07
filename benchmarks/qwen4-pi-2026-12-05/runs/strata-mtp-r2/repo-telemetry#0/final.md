All done. Changes:

- **`telemetry/parse.py`** — regex now accepts signs and exponents (`[+-]?` digits with optional `.fraction` and `[eE][±]exp`); `parse_lines()` returns `(records, skipped)`, skipping unparseable non-blank lines and ignoring blanks.
- **`telemetry/stats.py`** — p95 is now nearest-rank: `v[ceil(0.95*n) - 1]` (1-based ceil rank).
- **`telemetry/cli.py`** — unpacks the tuple from `parse_lines` and prints `skipped N` as its last line.
- **`tests/test_telemetry.py`** — added tests for negative/exponent parsing, nearest-rank p95, and `parse_lines` skipping. Also added `tests/__init__.py` so `python -m unittest discover -s tests -t .` works.

All 5 tests pass, and a CLI smoke test on a sample file produced correct output ending in `skipped 1`.