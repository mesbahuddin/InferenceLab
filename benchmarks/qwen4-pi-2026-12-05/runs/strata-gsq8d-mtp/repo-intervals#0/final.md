All 15 tests pass. Summary of changes:

**`schedule.py`**
- `merge()` now sorts the input first (fixing wrong results for unsorted input) and merges touching intervals (`s <= out[-1][1]` instead of `s <`), while still dropping empty intervals (`start >= end`).
- Added `free_slots(busy, start, end, min_len=0)`: merges `busy` (any order, overlaps allowed), clips busy intervals to the window, walks the merged intervals tracking a cursor, and collects the free gaps inside `[start, end)`, keeping only gaps ≥ `min_len`. Handles busy extending outside the window and fully-covering busy.

**`tests/test_schedule.py`** — added tests for unsorted input, touching intervals, nested/empty intervals, and `free_slots` (window clipping, min_len including boundary case). Also added `tests/__init__.py` so `unittest discover` works with the `-t .` layout.