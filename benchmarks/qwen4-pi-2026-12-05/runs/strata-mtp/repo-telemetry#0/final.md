All done. Summary of changes:

**`telemetry/parse.py`**
1. Regex now accepts negatives and exponents (and dot-leading forms like `.5`): `(-?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)` — so `-1.5e-3`, `2E+4`, `-2` parse.
2. `parse_lines()` now skips blank lines silently and catches `ValueError` on malformed non-blank lines, returning `(records, skipped)` as a tuple, where `skipped` counts non-blank lines it skipped.

**`telemetry/stats.py`**
- `p95` fixed to nearest-rank: `v[ceil(0.95 * n) - 1]` (1-based ceil(0.95·n)-th smallest).

**`telemetry/cli.py`**
- Unpacks `(records, skipped)` from `parse_lines()` and prints `skipped N` as its last line.

**`tests/test_telemetry.py`** — added tests for negative/exponent parsing, skip behavior of `parse_lines`, and p95 nearest-rank (20 values → 19; single value → itself). Also added `tests/__init__.py` so `python -m unittest discover -s tests -t .` can import the tests directory.

All 5 tests pass, and a manual CLI run on a log with a bad line correctly prints summaries followed by `skipped 1`.