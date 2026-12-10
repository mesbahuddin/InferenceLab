All 11 tests pass. Summary of changes:

**`schedule.py`**
- `merge()`: sorts intervals first (handles unsorted input), drops empty intervals (`start >= end`), merges intervals that touch (`s <= out[-1][1]` instead of `<`), and returns a sorted list of `(start, end)`.
- `free_slots(busy, start, end, min_len=0)`: merges `busy`, clips each interval to `[start, end)`, walks the gaps, and keeps only gaps with length `>= min_len`. Returns a sorted list of `(start, end)`; returns `[]` for an invalid window (`start >= end`).

**`tests/test_schedule.py`** — added coverage for unsorted input, touching intervals, empty-interval dropping, sorted output, and `free_slots` (no busy, gaps, unsorted/overlapping/out-of-window busy, `min_len`, full coverage, invalid window). Also added `tests/__init__.py` so discovery works with `-s tests -t .`.