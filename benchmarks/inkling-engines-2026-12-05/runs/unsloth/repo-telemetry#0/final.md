All done. Changes made:

**`telemetry/parse.py`**
- `LINE` regex now accepts negative numbers and exponents (e.g. `-1.5e-3`, `2E+4`) via `-?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?`.
- `parse_lines()` no longer raises: it skips blank lines silently and counts non-blank unparseable lines as `skipped`; returns `(records, skipped)`.

**`telemetry/stats.py`**
- `p95` is now nearest-rank: `ceil(0.95 * n)`-th smallest (1-based), i.e. `v[math.ceil(0.95*n) - 1]` after sorting.

**`telemetry/cli.py`**
- Unpacks `(records, skipped)` and prints `skipped N` as the last line.

**`tests/`**
- Added `tests/__init__.py` (discovery with `-t .` failed without it) and new tests for exponent/negative parsing, nearest-rank p95, and `parse_lines` skipping.

`python -m unittest discover -s tests -t .` → 5 tests, all passing. CLI verified end-to-end (prints per-sensor stats and `skipped 1`).