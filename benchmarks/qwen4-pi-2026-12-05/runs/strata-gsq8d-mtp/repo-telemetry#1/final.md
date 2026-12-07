All three tasks are complete and tests pass.

## Summary of changes

**1. `telemetry/parse.py` — `parse_line()` now accepts negatives & exponents**
- Replaced the value pattern `[0-9.]+` with a proper float regex: `[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?`, so `-1.5e-3`, `2E+4`, `-2.5`, `.5`, `5.` all parse.
- Rewrote `parse_lines()` to skip blank lines (uncounted) and unparseable non-blank lines (counted), returning a `(records, skipped)` tuple instead of raising on the first bad line.

**2. `telemetry/stats.py` — `summary()` p95 fixed**
- Changed `v[int(0.95 * len(v))]` (0-indexed, off-by-one, can go out of range) to the nearest-rank definition: `v[math.ceil(0.95 * n) - 1]` — the ceil(0.95·n)-th smallest value, 1-based.

**3. `telemetry/cli.py` — updated for the new `parse_lines` return shape**
- Unpacks `records, skipped = parse_lines(f)` and prints `skipped N` as the last line.

**Supporting changes**
- Added `tests/__init__.py` so `unittest discover` can import the `tests` package (previously discovery failed with "Start directory is not importable").
- Extended `tests/test_telemetry.py` with cases for negatives/exponents, p95 nearest-rank (n=1, n=4, n=20), and `parse_lines` skipping/blank handling.

Test run: `python -m unittest discover -s tests -t .` → **Ran 6 tests ... OK**.

CLI smoke test confirms correct parsing of exponents/negatives and the `skipped 2` final line (blank lines correctly excluded from the count).