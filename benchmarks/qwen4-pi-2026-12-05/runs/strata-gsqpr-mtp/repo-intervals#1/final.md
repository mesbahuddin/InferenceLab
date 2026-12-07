Done. All 19 tests pass.

**Changes:**

- `schedule.py`
  - `merge()`: now sorts input first (fixes unsorted order), drops intervals with `start >= end`, and merges touching intervals (`s <= out[-1][1]` instead of `s <`).
  - Added `free_slots(busy, start, end, min_len=0)`: filters busy intervals to those intersecting the window, clips them to the window, walks a cursor to collect free gaps, and returns only gaps with `end - start >= min_len` as a sorted list of tuples.
- `tests/test_schedule.py`: expanded from 1 to 19 tests covering unsorted/touching/contained/invalid inputs for `merge()`, and window clipping, busy outside the window, `min_len` filtering, and empty inputs for `free_slots()`.
- `tests/__init__.py`: added because Python 3.14's unittest discovery requires the start directory to be importable.

```
$ python -m unittest discover -s tests -t .
Ran 19 tests in 0.000s
OK
```