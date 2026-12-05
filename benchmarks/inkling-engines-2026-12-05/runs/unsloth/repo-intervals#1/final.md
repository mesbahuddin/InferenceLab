All 11 tests pass. Summary of changes:

**`schedule.py`** — rewrote `merge()` and added `free_slots()`:
- `merge()` now sorts intervals first (order-independent), drops intervals with `start >= end`, and merges intervals that merely touch (`s <= out[-1][1]` instead of `s < out[-1][1]`). Output is a sorted list of `(start, end)` tuples.
- `free_slots(busy, start, end, min_len=0)` merges `busy`, clips each interval to the window, walks the merged intervals emitting the gaps between them (plus the leading/trailing gaps), and keeps only gaps with `end - start >= min_len`. Empty/invalid windows return `[]`.

**`tests/test_schedule.py`** — added tests for unsorted input, touching intervals, dropped empty intervals, sorted output with gaps, and `free_slots` (basic, unsorted/overlapping/outside-window busy, `min_len` filter, empty busy, full coverage). Also added `tests/__init__.py` so `discover -s tests -t .` works.