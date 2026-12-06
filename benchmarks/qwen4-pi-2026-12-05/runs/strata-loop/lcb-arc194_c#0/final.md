The task is complete. `solution.py` is written and fully validated.

## Summary

**Problem:** Make binary sequence `A` equal to `B` by flipping bits, where each flip costs the sum of `C_k` over bits that are `1` *after* the flip. Minimize total cost.

**Key insight (discovered via Dijkstra brute-force exploration):** The optimal strategy has a clean structure:
- Classify indices into **D1** (`A=1,B=0`, must flip off), **D0** (`A=0,B=1`, must flip on), and **K** (common ones, `A=B=1`).
- Do all "off" flips first (sorted by `C` descending), then all "on" flips (sorted by `C` ascending).
- Some common ones may be worth "excursing" — flipping them off early and back on later to reduce weight during intermediate flips. The optimal excursion set **S** is always a threshold set `{common one with C ≥ t}`, i.e., a prefix when common ones are sorted by cost descending.

**Algorithm (O(N log N)):**
1. Sort D1, D0 ascending and K descending by a strict key `(C, index)` (handles ties consistently).
2. Compute baseline cost with `S = ∅` in closed form.
3. Incrementally add common ones (descending) to `S`, computing each marginal cost change `Δ` in O(log N) via binary search + prefix sums, tracking the running minimum.

**Validation:**
- ✅ All 3 samples pass (16, 0, 2867)
- ✅ ~2500 random instances matched the true Dijkstra optimum — 0 mismatches — covering heavy ties, all-equal/bimodal/geometric/wide `C` distributions, and edge cases (N=1, A=B, full flips)
- ✅ Optimum-over-prefixes proven equal to optimum-over-all-subsets
- ✅ Fast: ~0.2s for N = 2×10⁵ (well within limits)