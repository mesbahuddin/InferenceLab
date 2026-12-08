All done. Summary of changes:

**`telemetry/parse.py`**
- Regex value pattern now accepts negatives, exponents, and signs: `[-+]?[0-9]*\.?[0-9]+(?:[eE][-+]?[0-9]+)?`
- `parse_lines()` now returns `(records, skipped)` — skips blank lines silently, skips unparseable non-blank lines and counts them.

**`telemetry/stats.py`**
- p95 fixed to nearest-rank: `v[ceil(0.95 * n) - 1]` (was `v[int(0.95 * n)]`, which was off-by-one and IndexError-prone at n=1).

**`telemetry/cli.py`**
- Unpacks `(records, skipped)` and prints `skipped N` as its last line.

**`tests/test_telemetry.py`**
- Added tests for negative/exponent parsing, nearest-rank p95, and skip behaviour. Also added `tests/__init__.py` since Python 3.14's test discovery requires the start directory to be importable.

All 5 tests pass, and the CLI works end-to-end (verified with a sample log containing a bad line, blank line, and exponent values).