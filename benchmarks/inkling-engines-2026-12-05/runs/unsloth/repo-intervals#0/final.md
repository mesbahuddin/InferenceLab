All 12 tests pass. Summary of changes:

**`schedule.py`**
- `merge()`: now sorts intervals first, drops empty intervals (`start >= end`), and merges intervals that touch (`s <= last_end` instead of `s < last_end`).
- Added `free_slots(busy, start, end, min_len=0)`: clips busy intervals to `[start, end)`, merges them, and returns the gaps at least `min_len` long, sorted.

**`tests/`**
- Added `tests/__init__.py` so `python -m unittest discover -s tests -t .` works.
- Added tests for unsorted input, touching merge, empty-interval dropping, and `free_slots` (overlap, outside-window extension, `min_len`, full coverage, empty busy).