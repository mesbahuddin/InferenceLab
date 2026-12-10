All 10 tests pass. Summary of changes:

**`schedule.py`** (rewritten):
- `merge()`: drops empty intervals (`start >= end`), sorts by start, then merges overlapping **and touching** intervals (`s <= out[-1][1]`), returning a sorted list.
- `free_slots(busy, start, end, min_len=0)`: merged busy intervals are clamped to the window; gaps are computed between cursor and the next clamped busy interval (and after the last one), keeping only gaps with length `>= min_len`; returns a sorted list.

**Tests** (`tests/test_schedule.py`): added `tests/__init__.py` so `discover -s tests -t .` works, plus new test classes covering unsorted input, touching-interval merge, empty-interval dropping, sorted output, and `free_slots` (basic gaps, unsorted/overlapping/out-of-window busy, min_len filtering, no gaps, empty window).