All done. Summary of changes:

- **`telemetry/parse.py`**
  - `LINE` regex now accepts negatives and exponents: `value=([-+]?[0-9]*\.?[0-9]+([eE][-+]?[0-9]+)?)`
  - `parse_lines(lines)` now skips unparseable lines (blank lines skipped but not counted) and returns `(records, skipped)`.
- **`telemetry/stats.py`** — `p95` is now nearest-rank: `v[ceil(0.95 * n) - 1]` on the sorted values (previously `v[int(0.95*n)]`, which was off-by-one and could index out of range).
- **`telemetry/cli.py`** — unpacks `(records, skipped)` and prints `skipped N` as the last line.
- **`tests/test_telemetry.py`** — added tests for negative/exponent parsing, nearest-rank p95, and `parse_lines` skipping. Also added `tests/__init__.py` so `unittest discover` works.

Verification: all 5 tests pass, and the CLI ran correctly on a sample file with a bad line and a blank line, ending with `skipped 1`.