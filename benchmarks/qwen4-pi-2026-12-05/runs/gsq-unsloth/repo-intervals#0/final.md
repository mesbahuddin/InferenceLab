All 18 tests pass. Summary of changes:

**`schedule.py`**
- `merge()`: sorts the input first, drops empty intervals (`start >= end`), and merges touching intervals (`s <= out[-1][1]` instead of `s <`), returning a sorted list of `(start, end)` tuples.
- Added `free_slots(busy, start, end, min_len=0)`: clips busy intervals to the window `[start, end)`, merges them (handling any order, overlaps, out-of-window and empty intervals), then collects the gaps, keeping only those of length ≥ `min_len`. Handles empty/inverted windows.

**`tests/test_schedule.py`**
- Added tests for unsorted input, touching intervals, chains of touching intervals, contained/disjoint intervals, empty input, and a full suite for `free_slots` (basic, unsorted/overlapping busy, busy outside/covering the window, `min_len` edge cases, empty windows, etc.).

**`tests/__init__.py`** — added (empty) so `unittest discover -s tests -t .` runs on this setup.

Verified: `python -m unittest discover -s tests -t .` → `Ran 18 tests ... OK`.