Done. All 17 tests pass.

**`schedule.py`**
- `merge()`: now sorts input (dropping empty `start >= end` intervals) and merges touching intervals (`s <= out[-1][1]` instead of `s <`).
- `free_slots(busy, start, end, min_len=0)`: merges `busy` (any order, overlapping, extending outside the window), clips busy intervals to the window, sweeps to collect free gaps, and filters by `min_len`. Returns a sorted list of `(start, end)` tuples.

**`tests/test_schedule.py`**
- Kept the original test, added coverage for unsorted input, touching-interval merging, empty/dropped intervals, and many `free_slots` cases (busy outside window, overlapping/unsorted busy, min_len filtering, empty window/busy, sorted results).
- Added `tests/__init__.py` since `unittest discover` required the tests directory to be importable.