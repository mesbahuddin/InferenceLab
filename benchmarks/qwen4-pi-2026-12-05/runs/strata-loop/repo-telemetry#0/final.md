All 6 tests pass. Changes made:

**`telemetry/parse.py`**
- Regex now accepts optional sign and exponent: `(-?[0-9]*\.?[0-9]+(?:[eE][-+]?[0-9]+)?)`, so `-1.5e-3` and `2E+4` parse (still rejecting `abc`).
- `parse_lines()` now skips blank lines silently and bad lines without raising, returning `(records, skipped)` where `skipped` counts only non-blank skipped lines.

**`telemetry/stats.py`**
- `p95` is now nearest-rank: `v[ceil(0.95 * n) - 1]` (with a `max(0, ...)` guard).

**`telemetry/cli.py`**
- Unpacks `(records, skipped)` and prints `skipped N` as its last line.

**`tests/test_telemetry.py`** — added tests for negative/exponent parsing, skip behavior, nearest-rank p95 (19 of 1..20), and CLI output; also added `tests/__init__.py` so `unittest discover -s tests -t .` works.