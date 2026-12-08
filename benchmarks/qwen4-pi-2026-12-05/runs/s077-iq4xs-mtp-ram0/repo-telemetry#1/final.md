All 6 tests pass. Summary of changes:

**`telemetry/parse.py`**
1. Fixed the `LINE` regex to accept negatives, leading `+`, and exponent notation: `[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?` — so `-1.5e-3` and `2E+4` now parse.
2. `parse_lines()` no longer raises on bad lines; it skips blank lines silently and counts unparseable non-blank lines, returning `(records, skipped)` with records as a tuple.

**`telemetry/stats.py`**
- p95 is now the nearest-rank 95th percentile: `v[ceil(0.95 * n) - 1]` of the sorted values (was `v[int(0.95 * n)]`, which could be off by one or out of range).

**`telemetry/cli.py`**
- Updated for the new `parse_lines` tuple return and prints `skipped N` as its last line.

**`tests/test_telemetry.py`**
- Added tests: negative/exponent parsing, nearest-rank p95, skip-and-count behavior, and CLI `skipped N` output. Also added `tests/__init__.py` (needed for `unittest discover` on this Python/Windows setup).