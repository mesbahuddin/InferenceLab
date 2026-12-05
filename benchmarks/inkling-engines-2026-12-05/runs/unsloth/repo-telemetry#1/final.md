All done. Summary of changes:

- `telemetry/parse.py`
  - Regex now accepts signed floats with exponents: `value=(-?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)` (e.g. `-1.5e-3`, `2E+4`).
  - `parse_lines()` now returns `(records, skipped)`: blank lines are ignored (not counted); non-blank lines that fail to parse are skipped and counted.
- `telemetry/stats.py`
  - p95 is now nearest-rank: `ceil(0.95 * n)`-th smallest value (1-based), via `math.ceil`.
- `telemetry/cli.py`
  - Unpacks the `(records, skipped)` tuple and prints `skipped N` as the last line.
- `tests/`
  - Added `tests/__init__.py` so `unittest discover` works.
  - Added tests for negative/exponent parsing, nearest-rank p95, and parse_lines skip behavior.

Test results: 5 tests, all passing (`python -m unittest discover -s tests -t .`). CLI smoke test confirms correct output including `skipped 1`.