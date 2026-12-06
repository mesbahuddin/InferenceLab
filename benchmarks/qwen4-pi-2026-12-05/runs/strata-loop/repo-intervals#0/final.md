All 16 tests pass. Summary of changes:

**`schedule.py`**
- `merge()`: now sorts input first (handles unsorted order), merges touching intervals (`s <= out[-1][1]` instead of `s <`), and drops empty intervals (`start >= end`).
- `free_slots(busy, start, end, min_len=0)`: new function. It merges `busy` (reusing `merge`), clips each interval to the window, walks the window with a cursor collecting free gaps, and filters gaps shorter than `min_len`. Handles unsorted/overlapping busy intervals and busy intervals extending outside the window.

**`tests/test_schedule.py`**
- Added tests for unsorted input, touching intervals, empty intervals, nested/disjoint cases, empty inputs, and for `free_slots`: gaps inside the window, busy extending outside, min_len filtering, full-window busy, and no-busy cases.

Also added `tests/__init__.py`, which was required for `python -m unittest discover -s tests -t .` to run on this Python version.