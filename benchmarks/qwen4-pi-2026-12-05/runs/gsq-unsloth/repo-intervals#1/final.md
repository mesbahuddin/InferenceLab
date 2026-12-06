Everything is done. Here's a summary of the changes:

### `schedule.py`

**`merge()` fix:**
1. **Sorting** — intervals are now sorted by start before merging, so unsorted input works correctly.
2. **Touching intervals** — changed `s < out[-1][1]` to `s <= out[-1][1]`, so intervals that touch (one ends exactly where the next starts) are merged.
3. **Empty intervals** — filtered out (`start >= end`) before processing.

**`free_slots(busy, start, end, min_len=0)` added:**
- Merges `busy` intervals (handles any order, overlaps, out-of-window).
- Clips to the `[start, end)` window.
- Walks through clipped busy intervals to find gaps.
- Filters gaps shorter than `min_len`.
- Returns sorted list of `(start, end)` tuples.

### `tests/test_schedule.py`
- Added comprehensive tests for `merge()` (unsorted, touching, empty, disjoint, contained).
- Added tests for `free_slots()` (basic gaps, no busy, full coverage, out-of-window, min_len filtering, empty window, edge cases).
- All 26 tests pass.