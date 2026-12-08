All 15 tests pass. Summary of changes:

**`schedule.py`**
- **`merge()`**: now sorts the input first (fixes unsorted input), drops empty intervals (`start >= end`), and uses `s <= out[-1][1]` instead of `s <` so touching intervals are merged.
- **`free_slots(busy, start, end, min_len=0)`** (new): merges `busy` (any order, may overlap), clips it to the window, walks the merged intervals to collect the gaps, and keeps only gaps of length ≥ `min_len`. Returns sorted `(start, end)` tuples; empty/degenerate windows return `[]`.

**`tests/test_schedule.py`**
- Added tests for unsorted input, touching intervals, contained intervals, empty-interval dropping, and extensive `free_slots` cases (overlaps, busy outside the window, `min_len` filtering, empty windows, full coverage).
- Added `tests/__init__.py` so `unittest discover` works (needed because the repo path contains a `#` character).