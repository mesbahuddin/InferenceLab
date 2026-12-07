All 14 tests pass. Summary of changes:

**`schedule.py`**
- `merge()`: drops empty intervals (`start >= end`), sorts input, and merges when `s <= out[-1][1]` so touching intervals (e.g. `(1,5)` + `(5,9)`) combine.
- Added `free_slots(busy, start, end, min_len=0)`: clips busy intervals to the window, merges them (any order/overlap/outside-window handled), then walks the gaps between covered regions, keeping only gaps ≥ `min_len`. Invalid windows (`start >= end`) return `[]`.

**`tests/test_schedule.py`**
- Kept the original overlap test and added 13 tests covering: unsorted input, touching merge, empty-interval dropping, containment, busy extending outside the window, gaps between busy blocks, `min_len` filtering, and invalid windows.

**`tests/__init__.py`** — added empty file so `python -m unittest discover -s tests -t .` can import the test package.