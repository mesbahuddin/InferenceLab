All done. Changes:

- `telemetry/parse.py`: `LINE` regex now accepts negatives and exponents (`-?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?`); `parse_lines()` now skips invalid/blank lines and returns `(records, skipped)` where `skipped` counts non-blank lines skipped.
- `telemetry/stats.py`: `p95` is now nearest-rank — `ceil(0.95 * n)`-th smallest value (0-based index `ceil(0.95*n) - 1`).
- `telemetry/cli.py`: unpacks the `(records, skipped)` tuple and prints `skipped N` as its last line.
- Added `tests/__init__.py` (needed for discovery) and new tests in `tests/test_telemetry.py` for parsing negatives/exponents, nearest-rank p95, and skip behavior.

All 5 tests pass (`python -m unittest discover -s tests -t .`), and the CLI output verified: `a: n=2 min=1 max=2 mean=1.500 p95=2` then `skipped 1`.