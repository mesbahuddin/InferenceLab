Done. `solution.py` is written and verified.

**Approach** — parse the runs of `s`. A valid trade must convert a maximal interior `1`-run `b` (with `0`-runs on both sides) to `0`s, then convert a maximal `0`-run (surrounded by `1`s) to `1`s. For each interior `1`-run `b`:
- First step removes `x[b]` ones; the two adjacent `0`-runs merge into one `0`-run of length `x[b-1]+x[b]+x[b+1]`.
- Second step can convert any maximal `0`-run in the resulting string: the merged run, or any kept `0`-run (prefix/suffix max over `0`-runs to get the best one fast).
- Final ones = `total_ones - x[b] + best_zero_run_length`. Take the max over all interior `1`-runs and the no-trade baseline.

**Checks**: all 4 samples pass; brute-force simulation on 500 random strings (n ≤ 12) matches; ~12 ms at n = 10⁵.