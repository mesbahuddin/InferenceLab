All done. All 6 tests pass. Summary of changes:

**`telemetry/parse.py`**
1. Regex now accepts negatives, exponents, leading `+`, `.5`, `2.` etc.: value pattern `[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?`
2. `parse_lines()` no longer raises on bad lines — it skips them and returns `(records, skipped)`, where blank lines are skipped silently and `skipped` counts only non-blank lines that fail to parse.

**`telemetry/stats.py`**
3. `p95` is now the nearest-rank 95th percentile: `ceil(0.95 * n)`-th smallest value (1-based), instead of the off-by-one `v[int(0.95 * n)]`.

**`telemetry/cli.py`**
4. Unpacks the new `(records, skipped)` tuple and prints `skipped N` as its last line.

**`tests/test_telemetry.py`**
- Added tests for negative/exponent parsing, nearest-rank p95 (n=20 → 19th value; n=3 → max), `parse_lines` skipping, and the CLI's `skipped 1` final line.

**`tests/__init__.py`**
- Added (empty) so `python -m unittest discover -s tests -t .` can import the test package.