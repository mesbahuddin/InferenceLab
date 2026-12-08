Done. All 12 tests pass with the exact command from TASK.md.

## Changes

**`schedule.py`**
- `merge()` now:
  - sorts the input first (fixes unsorted input),
  - drops empty intervals (`start >= end`),
  - merges touching intervals by changing `s < out[-1][1]` → `s <= out[-1][1]`.
- Added `free_slots(busy, start, end, min_len=0)`:
  - clips `busy` intervals to the window, merges them, walks the gaps left-to-right, and returns gaps ≥ `min_len` as sorted `(start, end)` tuples.

**`tests/test_schedule.py`** — expanded coverage: unsorted input, touching merge, empty-interval dropping, contained/duplicate intervals, plus `free_slots` tests (overlapping/unsorted busy, busy outside/covering the window, `min_len` filtering, empty busy).

**`tests/__init__.py`** — added an empty file so `python -m unittest discover -s tests -t .` can treat `tests/` as a package (without it, discovery raised `ImportError: Start directory is not importable`).

```
$ python -m unittest discover -s tests -t .
Ran 12 tests in 0.000s
OK
```