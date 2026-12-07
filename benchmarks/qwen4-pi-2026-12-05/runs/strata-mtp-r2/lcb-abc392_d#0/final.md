Done. The solution is complete in `solution.py`.

## Summary

**Problem:** Choose 2 of N dice to maximize the probability that both show the same number.

**Approach:** For dice i and j, the match probability is `Σ_v count_i(v)·count_j(v) / (K_i·K_j)`. Since N ≤ 100 (≤ 4950 pairs), I build a `Counter` for each die's faces and compute all pairwise dot products, iterating over the die with fewer distinct faces per pair.

**Key fix during development:** My first version swapped the two counters in-place to pick the smaller one, which corrupted the outer loop's counter for subsequent iterations — the stress test caught 32 mismatches, and I fixed it using separate `small, big` variables.

**Verification:**
- Both provided samples match exactly
- 200 random stress cases all match a brute-force reference
- Worst-case-sized inputs (N=100, sum of K = 10⁵) run in well under 0.3 seconds, and results verified against brute force

**Final file:** `solution.py` — reads stdin, prints the answer with 15 decimal places (tolerance 10⁻⁸ easily met).