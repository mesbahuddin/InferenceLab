All done. Changes made:

**`telemetry/parse.py`**
- Fixed the value regex to accept negatives, leading `+`, and exponents: `value=([+-]?\d+(?:\.\d*)?(?:[eE][+-]?\d+)?)` (kept the capture group so `parse_line` still works).
- `parse_lines(lines)` now skips blank lines silently and skips non-blank lines that fail to parse, returning a `(records, skipped)` tuple where `skipped` counts only the non-blank bad lines.

**`telemetry/stats.py`**
- `p95` is now nearest-rank: `v[math.ceil(0.95 * len(v)) - 1]` (the ceil(0.95·n)-th smallest, 1-based) instead of the off-by-one `v[int(0.95 * n)]`.

**`telemetry/cli.py`**
- Unpacks the new `(records, skipped)` tuple and prints `skipped N` as its last line.

**`tests/test_telemetry.py`** — added tests for negative/exponent parsing, garbage rejection, nearest-rank p95 (n=20 → 19, n=10 → max, n=1), and `parse_lines` skipping behavior. Also added `tests/__init__.py` because the `#` in the repo path made `unittest discover` fail without it.

All 6 tests pass, and a manual CLI run confirms correct output ending with `skipped 1`.