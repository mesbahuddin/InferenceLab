All done. Summary of changes:

**`telemetry/parse.py`**
- `LINE` regex value pattern now accepts optional sign, decimals, and exponents: `[-+]?[0-9]*\.?[0-9]+(?:[eE][-+]?[0-9]+)?` — so `-1.5e-3` and `2E+4` parse.
- `parse_lines()` now skips unparseable and blank lines instead of raising, returning `(records, skipped)` where `skipped` counts only non-blank skipped lines.

**`telemetry/stats.py`**
- p95 fixed to nearest-rank: `v[ceil(0.95 * n) - 1]` (was `v[int(0.95 * n)]`).

**`telemetry/cli.py`**
- Unpacks the new `(records, skipped)` tuple and prints `skipped N` as its last line.

**`tests/test_telemetry.py`**
- Added tests for negative/exponent parsing, nearest-rank p95 (19th of 20 = 19.0), and skipping behavior; added `tests/__init__.py` so `unittest discover` works.

All 5 tests pass, and a manual CLI run confirms correct output ending with `skipped 1`.