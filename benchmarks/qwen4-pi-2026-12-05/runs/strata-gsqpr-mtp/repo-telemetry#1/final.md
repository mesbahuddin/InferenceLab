All three task items are complete:

1. **`telemetry/parse.py`** — the value regex now accepts negatives and exponents: `(-?\d+(\.\d+)?|-?\.\d+)(?:[eE][-+]?\d+)?`, so `-1.5e-3` and `2E+4` parse correctly.

2. **`telemetry/stats.py`** — `p95` now uses nearest-rank: `ceil(0.95 * n)`-th smallest value (1-based), via `math.ceil` with a safe clamp to the list length.

3. **`telemetry/parse.py` / `telemetry/cli.py`** — `parse_lines()` now skips blank lines (not counted) and non-blank lines that fail to parse (counted), returning `(records, skipped)`. `cli.py` unpacks the tuple and prints `skipped N` as its last line.

Additional changes:
- Added `tests/__init__.py` so `unittest discover -s tests -t .` works on Python 3.14.
- Added tests for negative/exponent parsing, nearest-rank p95 (both n=20 and n=5 cases), bad-line raising, and skip counting.

Verified: all 7 tests pass, and the CLI runs correctly on a sample log (parses `-1.5e-3`, skips 1 bad line, prints `skipped 1`).