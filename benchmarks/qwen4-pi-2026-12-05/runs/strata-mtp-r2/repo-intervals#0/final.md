All 16 tests pass. Summary of changes:

**`schedule.py`**
- `merge()`: now sorts the input before merging, drops empty intervals (`start >= end`), and merges touching intervals by using `s <= out[-1][1]` instead of `s <`.
- Added `free_slots(busy, start, end, min_len=0)`: merges and clips `busy` to the window, walks the busy intervals in order to collect the free gaps, keeps only gaps with length ≥ `min_len`, and returns a sorted list of `(start, end)` tuples.

**`tests/`**
- Added `tests/__init__.py` so `python -m unittest discover -s tests -t .` can import the package.
- Added `tests/test_schedule_more.py` covering unsorted input, touching intervals, dropped empty intervals, busy extending outside the window, `min_len` filtering, and multi-interval gaps.