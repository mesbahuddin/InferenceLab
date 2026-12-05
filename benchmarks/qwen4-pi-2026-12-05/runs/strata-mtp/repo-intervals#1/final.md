All 17 tests pass. Summary of changes:

**`schedule.py`**
- **`merge()`**: now sorts input first (handles unsorted input) and uses `s <= out[-1][1]` instead of `s <` so touching intervals like `(1, 4)` and `(4, 7)` merge into `(1, 7)`. Empty intervals (`start >= end`) are dropped.
- **`free_slots(busy, start, end, min_len=0)`**: new function — merges `busy` (any order, overlapping), clips each busy interval to the `[start, end)` window, walks the window collecting uncovered gaps, then filters gaps shorter than `min_len`. Returns a sorted list of `(start, end)` tuples.

**`tests/test_schedule.py`**
- Added coverage: unsorted input, touching intervals, disjoint, empty-interval dropping, containment, plus extensive `free_slots` tests (busy outside window, busy extending past edges, overlaps, `min_len` filtering, empty window/busy).

Note: I added `tests/__init__.py` because the working directory path contains a `#` (in `repo-intervals#1`), which breaks unittest discovery without it.