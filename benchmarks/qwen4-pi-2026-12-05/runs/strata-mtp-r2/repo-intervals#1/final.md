All 16 tests pass. Summary of changes:

**`schedule.py`**
- `merge()`: now sorts input first, drops empty intervals (`start >= end`), and merges touching intervals (`s <= out[-1][1]` instead of `s <`).
- Added `free_slots(busy, start, end, min_len=0)`: merges the busy intervals (any order, overlapping, possibly extending outside the window), clips them to `[start, end)`, walks the gaps with a cursor, and returns sorted `(start, end)` tuples of free gaps at least `min_len` long.

**`tests/test_schedule.py`**
- Expanded coverage: unsorted input, touching intervals, empty/contained intervals, busy outside/covering the window, min_len filtering, empty busy, sortedness.
- Added `tests/__init__.py` so `unittest discover -s tests -t .` works on this setup.