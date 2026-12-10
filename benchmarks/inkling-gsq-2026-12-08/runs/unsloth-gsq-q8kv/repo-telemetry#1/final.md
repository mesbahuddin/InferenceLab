Done. Changes:

- `telemetry/parse.py`: regex now accepts signed values with decimals and exponents (`-1.5e-3`, `2E+4`); `parse_lines` now skips blank lines silently and non-blank lines that fail to parse (counting them), returning `(records, skipped)`.
- `telemetry/stats.py`: p95 is now nearest-rank — `ceil(0.95 * n)`-th smallest (1-based), instead of `v[int(0.95 * len(v))]`.
- `telemetry/cli.py`: unpacks `(records, skipped)` from `parse_lines` and prints `skipped N` as the last line.
- Added `tests/__init__.py` (needed for discovery) and tests covering negatives/exponents, nearest-rank p95, and skip counting.

All 5 tests pass.