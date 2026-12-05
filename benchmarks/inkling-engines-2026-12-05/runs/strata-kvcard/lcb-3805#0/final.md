Brute-force verification passes (3000 random strings, lengths 1–12, zero mismatches).

**Solution** in `solution.py`:
- Parse the runs of `s`, compute total ones, and precompute prefix/suffix maxima over the zero-run lengths.
- For each 1-run that is surrounded by 0s in the augmented string (i.e. it doesn't touch either end of `s`), simulate the first trade: that run becomes 0s, merging with its adjacent zero-runs into one big zero-run.
- The best second trade is the longer of: (a) that merged zero-run (`left + len + right`), or (b) any other zero-run outside the two merged ones (via prefix/suffix maxima, O(1) per candidate).
- Answer is the max of `total` (no trade) and all candidates — O(n) overall.

All four samples pass and the algorithm is efficient for the hidden 1e5-length tests.