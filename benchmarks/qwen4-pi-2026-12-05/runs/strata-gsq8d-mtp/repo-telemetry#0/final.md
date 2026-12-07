All done. Summary of changes:

**`telemetry/parse.py`**
- Value regex now accepts negatives and exponents: `[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?` — so `-1.5e-3` and `2E+4` parse.
- `parse_lines(lines)` no longer raises on bad input; it skips unparseable lines (blanks ignored, not counted) and returns `(records, skipped)`.

**`telemetry/stats.py`**
- `p95` is now nearest-rank: the `ceil(0.95 * n)`-th smallest value (1-based), via `v[max(0, math.ceil(0.95 * len(v)) - 1)]`.

**`telemetry/cli.py`**
- Unpacks `(records, skipped)` and prints `skipped N` as its last line.

**`tests/test_telemetry.py`** — added tests for negative/exponent parsing, `parse_line` still raising on genuinely bad lines, nearest-rank p95 (n=20 → 19th value, n=1 → the value itself), and `parse_lines` skipping/blank behavior. Also added `tests/__init__.py` so `unittest discover -s tests -t .` works on this Python version.

Verification:
- `python -m unittest discover -s tests -t .` → **7 tests, all OK** (2 original + 5 new)
- CLI smoke test on a file with a bad line prints the summary followed by `skipped 1`.