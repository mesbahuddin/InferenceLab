All done — 5 tests pass. Summary of changes:

**`telemetry/parse.py`**
- Regex now accepts negative and exponent values: `value=-?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?` (so `-1.5e-3`, `2E+4` parse).
- `parse_lines()` now skips unparseable non-blank lines (blank lines skipped silently, not counted) and returns `(records_tuple, skipped_count)`.

**`telemetry/stats.py`**
- `p95` is now the nearest-rank percentile: `v[ceil(0.95 * n) - 1]` of the sorted values, instead of `v[int(0.95 * n)]`.

**`telemetry/cli.py`**
- Unpacks the new `(records, skipped)` tuple and prints `skipped N` as its last line. Verified: garbage lines are skipped and the report still prints correctly.

**`tests/test_telemetry.py`**
- Added tests for negative/exponent parsing, nearest-rank p95 (n=20 → 19th smallest; n=1 → the only value), and `parse_lines` skipping behavior. Also added `tests/__init__.py` so `unittest discover` can find the package.