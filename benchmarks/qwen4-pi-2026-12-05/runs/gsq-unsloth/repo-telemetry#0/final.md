All three issues are fixed and verified. Here's a summary of the changes:

### `telemetry/parse.py`
- **Regex** (`LINE`): Changed `([0-9.]+)` → `([+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)` to accept negatives, exponents (`-1.5e-3`, `2E+4`), leading dots (`.5`), etc.
- **`parse_lines()`**: Changed from list comprehension (raises on first bad line) to a loop that catches `ValueError`, skips blank lines without counting them, counts non-blank failures in `skipped`, and returns `(records, skipped)`.

### `telemetry/stats.py`
- **`summary()` p95**: Changed `v[int(0.95 * len(v))]` → `v[math.ceil(0.95 * len(v)) - 1]` — nearest-rank 95th percentile (ceil(0.95×n)-th smallest, 1-based).

### `telemetry/cli.py`
- Unpacked the tuple from `parse_lines()`: `records, skipped = parse_lines(f)`
- Added `print(f"skipped {skipped}")` as the last output line.

### `tests/test_telemetry.py`
- Added 14 new tests covering: negative/exponent parsing, p95 correctness at various sizes (n=1,3,20,100), and `parse_lines` skip behavior. All 16 tests pass.