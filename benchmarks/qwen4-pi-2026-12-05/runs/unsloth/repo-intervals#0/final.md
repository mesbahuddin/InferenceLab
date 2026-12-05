All 16 tests pass. Done.

## Changes in `schedule.py`

**Fixed `merge()`:**
- Now sorts the input first (`sorted(...)`), so unsorted input works.
- Drops empty intervals (`start >= end`) up front.
- Changed `s < out[-1][1]` → `s <= out[-1][1]`, so touching intervals like `(1, 5)` and `(5, 9)` merge into `(1, 9)`.

**Added `free_slots(busy, start, end, min_len=0)`:**
- Merges `busy` (which may be unsorted, overlapping, or extend outside the window).
- Walks the merged busy list, clipping each busy interval to the `[start, end)` window, and collects the uncovered gaps.
- Keeps only gaps with length `>= min_len`, returning a sorted list of `(start, end)` tuples.

I also expanded `tests/test_schedule.py` to cover the new behavior (unsorted input, touching merges, dropped empties, gaps with busy extending outside the window, `min_len`, etc.) and added `tests/__init__.py` so discovery with `-t .` works.

Run with:
```
python -m unittest discover -s tests -t .
```