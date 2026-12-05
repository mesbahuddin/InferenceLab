All done — 6 tests pass. Summary of changes:

**`telemetry/parse.py`**
- Value regex now accepts negatives, decimals, and exponents: `[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?` (so `-1.5e-3`, `2E+4`, etc. parse).
- `parse_lines(lines)` now returns `(records, skipped)`: blank lines are ignored, malformed lines are skipped and counted in `skipped`.

**`telemetry/stats.py`**
- `p95` is now nearest-rank: `v[ceil(0.95 * n) - 1]` (1-based ceil rank), e.g. for n=100 it's the 95th smallest, not index 95 (6th largest → previously wrong).

**`telemetry/cli.py`**
- Unpacks the tuple from `parse_lines` and prints `skipped N` as the last line.

**`tests/test_telemetry.py`**
- Added tests for negative/exponent parsing, skip counting, and nearest-rank p95 (n=100 → 95, n=10 → 10, n=1 → the value).

**`tests/__init__.py`** — added (empty) so `unittest discover -s tests -t .` works.

Also verified the CLI end-to-end on a sample log with a bad line and blank line — output ends with `skipped 1` and p95 is correct.