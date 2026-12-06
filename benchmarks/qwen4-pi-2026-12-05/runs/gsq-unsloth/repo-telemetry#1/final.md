All done. Changes made:

**`telemetry/parse.py`**
- Regex now accepts negatives and exponents: `value=([-+]?[0-9]*\.?[0-9]+(?:[eE][-+]?[0-9]+)?)` — so `-1.5`, `-1.5e-3`, `2E+4` parse.
- `parse_lines()` now skips unparseable lines and returns `(records, skipped)`; blank lines are skipped without counting.

**`telemetry/stats.py`**
- p95 is now the nearest-rank 95th percentile: `ceil(0.95 * n)`-th smallest value (1-based), instead of the off-by-one `v[int(0.95 * len(v))]` (which also crashed at certain counts... it used 0-based indexing incorrectly).

**`telemetry/cli.py`**
- Unpacks `(records, skipped)` and prints `skipped N` as its last line.

**`tests/test_telemetry.py`**
- Added tests for negative/exponent parsing, `parse_lines` skipping, and nearest-rank p95. Also added `tests/__init__.py` so `unittest discover` works on this Python 3.14 environment.

Verified:
```
$ python -m unittest discover -s tests -t .
Ran 7 tests ... OK

$ python -m telemetry.cli /tmp/log.txt   # includes a garbage line, a blank line, and -2e3
a: n=3 min=-2000 max=9 mean=-663.333 p95=9
skipped 1
```
(p95 for [−2000, 1, 9]: ceil(0.95·3)=3 → 3rd smallest = 9 ✓)