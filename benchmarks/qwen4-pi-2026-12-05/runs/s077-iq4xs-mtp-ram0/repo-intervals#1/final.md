All 19 tests pass. Summary of changes:

**`schedule.py`**
- **`merge()`** fixed:
  - Now sorts the input first (`sorted(intervals)`), so unsorted input works.
  - Merges touching intervals (`s <= out[-1][1]` instead of `s < out[-1][1]`).
  - Drops empty intervals (`s >= e`) up front.
- **`free_slots(busy, start, end, min_len=0)`** added:
  - Merges `busy` (handles unsorted/overlapping/outside-window input), clips each busy interval to the window, walks the gaps between busy blocks, and returns sorted `(start, end)` free gaps with length ≥ `min_len` (zero-length gaps are dropped).

**`tests/test_schedule.py`** — expanded from 1 test to 19: unsorted input, touching intervals, nested intervals, empty-interval handling, gaps with busy intervals extending outside the window, `min_len` filtering, and degenerate windows. Also added `tests/__init__.py` so `unittest discover` works on this Python 3.14 setup.

```
$ python -m unittest discover -s tests -t .
Ran 19 tests in 0.000s — OK
```