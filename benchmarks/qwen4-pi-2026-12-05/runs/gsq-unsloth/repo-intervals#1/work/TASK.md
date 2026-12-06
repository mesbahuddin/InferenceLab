# Task

schedule.py merges busy [start, end) time intervals for our test-bench booking tool. merge() gives wrong results when the input is not sorted, and it keeps intervals that touch (one ends exactly where the next starts) apart; they must be merged. Fix merge() (it returns a sorted list of (start, end) tuples; empty intervals with start >= end are dropped).
Then add free_slots(busy, start, end, min_len=0): the free [start, end) gaps inside the window [start, end), as a sorted list of (start, end) tuples, keeping only gaps at least min_len long. busy is in any order, may overlap, and may extend outside the window.

The tests are in `tests/` (run them with `python -m unittest discover -s tests -t .`). Change the code in place; you may add tests.
