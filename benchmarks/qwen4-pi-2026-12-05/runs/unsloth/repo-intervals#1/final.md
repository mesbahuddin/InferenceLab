All 16 tests pass. Summary of changes:

**`schedule.py`**
- `merge()`: now sorts the input first (handles unsorted order), drops intervals with `start >= end`, and merges touching intervals by using `s <= out[-1][1]` instead of `s <`.
- `free_slots(busy, start, end, min_len=0)`: new function — clips busy intervals to the window, merges them via `merge()`, walks through collecting gaps of length ≥ `min_len`, and never emits empty gaps (e.g., when busy covers the window fully).

**`tests/`**
- Added `tests/__init__.py` (was required for `unittest discover` to work at all).
- `tests/test_schedule.py`: extended with tests for unsorted input, touching/nested intervals, dropped empty intervals, and a `TestFreeSlots` class covering gaps, unsorted/overlapping/outside busy intervals, `min_len` filtering, and empty windows.