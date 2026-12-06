All 13 tests pass. Summary of changes:

**`schedule.py`**
- `merge()` now sorts input first, drops empty intervals (`start >= end`), and merges touching intervals (`s <= out[-1][1]` instead of `s <`).
- Added `free_slots(busy, start, end, min_len=0)`: merges/clips the busy intervals to the window, walks them in order, and returns sorted free gaps of length ≥ `min_len`.

**`tests/test_schedule.py`**
- Expanded coverage: unsorted input, touching intervals, duplicates/contained intervals, empty drops, and `free_slots` cases (overlaps, busy extending outside the window, window fully/partially covered, `min_len` filtering). Added `tests/__init__.py` so `unittest discover` can import the package.