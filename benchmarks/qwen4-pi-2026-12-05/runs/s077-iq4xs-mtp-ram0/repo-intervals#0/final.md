All 18 tests pass.

**`schedule.py`**
- `merge()`: sorts the input first (was returning garbage for unsorted input), drops empty intervals (`start >= end`), and merges on `s <= out[-1][1]` so touching intervals join (was `s <`, which kept `(1,5)` and `(5,9)` apart).
- `free_slots(busy, start, end, min_len=0)`: normalizes the window via `merge`, merges+clips busy intervals to it, then sweeps the cursor to emit gaps at least `min_len` long, as a sorted list of `(start, end)`.

**`tests/test_schedule.py`** — added cases for unsorted input, touching/nested chains, empty-interval dropping, plus `free_slots` overlap/out-of-window/min_len/window-edge coverage. I also added `tests/__init__.py` so `unittest discover -s tests -t .` can import the package.