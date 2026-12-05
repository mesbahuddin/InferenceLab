Done. `solution.py` is complete and verified.

**Approach** (O(n)):
- Build maximal runs of `1`s and `0`s.
- Baseline: no trade → initial count of `1`s.
- For each `1`-run surrounded by `0`s (i.e., not touching the string ends — equivalently, not touching the augmented ends), flip it to `0`s. After the flip it merges with its two adjacent `0`-runs, forming a new `0`-run of length `p + len + q`. The best second move flips the longest `0`-run in the new string back to `1`s (the merged one, or any other surviving `0`-run), giving `initial - len + max(merged, other_max)`.
- Longest surviving `0`-runs are computed in O(1) per candidate using prefix/suffix max arrays.

**Verification:**
- All 4 samples in `samples/samples.json` pass.
- Brute-force comparison on 5000 random strings (n ≤ 10) matches exactly.
- Large inputs (n = 100,000) run in ~0.017 s.