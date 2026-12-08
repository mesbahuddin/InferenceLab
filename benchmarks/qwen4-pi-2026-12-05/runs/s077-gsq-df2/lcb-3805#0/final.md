Done. `solution.py` contains the completed solution.

**Reasoning / approach** (O(n) time, O(n) space):

- Work on `t = '1' + s + '1'`. Every maximal run of `0`s in `t` is bounded by `1`s, and only a maximal `1`-run that doesn't touch either end is "surrounded by `0`s" (so removable).
- A trade = convert one such `1`-run (length `k`, with left zero-run `a` and right zero-run `b`) to `0`s, then convert one maximal `0`-run to `1`s. Since conversion preserves length, filling the newly merged run (`a + k + b`) yields net gain `a + b`. Filling some *other* zero run `m` yields `m - k` (kept in the code via prefix/suffix maxima for completeness, though it's always dominated by an adjacent block's gain).
- Answer = `count('1')` + best gain (0 if no valid trade exists, e.g. `"01"`).

Verified: all 4 samples pass, and it matched a brute-force simulator on 20,000 random strings (n ≤ 12). Timing on n = 10⁵ inputs is ~0.02 s.