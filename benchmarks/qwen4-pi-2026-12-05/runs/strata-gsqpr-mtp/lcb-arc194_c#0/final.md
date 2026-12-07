Done. The task is complete — `solution.py` passes all three samples and edge cases.

## Summary

**Problem analysis:** Each flip operation costs the sum `Σ AₖCₖ` of the post-flip state. Equivalently, total cost = `Σₖ Cₖ · (number of operations where Aₖ = 1 after the flip)`.

**Key structure discovered** (validated by Dijkstra brute-force on small cases, since a naive "flip each mismatch once" approach gave 3300 instead of 2867 on sample 3):

1. Each mismatched index is flipped exactly once; matching-0s never flipped.
2. **Matching-1s may be flipped twice** (down early, back up late) — this replaces a cost of `m·Cₖ` with a much smaller contribution. Experiments showed the optimal set to flip is always the *top-k by cost* among matching-1s, for some k.
3. By an exchange argument, 1→0-flips and "11-down" flips occupy the earliest operations (sorted descending by C, paying `C·(j−1)`), and 0→1-flips and "11-up" flips occupy the latest operations (sorted ascending by C, paying `C·(m−j+1)`).

**Algorithm (O(N log N)):** classify indices into E10 (1→0), E01 (0→1), E11 (matching 1s). Compute the base cost for flipping none of E11, then incrementally add the E11 costs in descending order, tracking the min. Each incremental step uses two Fenwick trees (counts + sums) to compute the cost delta in O(log N).

**Verification:**
- All 3 samples match (16, 0, 2867)
- 800+ random small cases cross-checked against exact Dijkstra brute-force on the 2^N state graph — all match
- Runs in ~0.37s for N = 200,000