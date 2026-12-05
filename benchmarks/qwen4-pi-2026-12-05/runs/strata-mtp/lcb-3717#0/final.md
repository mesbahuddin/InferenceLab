Done. `solution.py` is complete and verified.

**Approach:**
1. **Window cost** — `cost[s]` = minimum operations to make `nums[s:s+x]` all equal, which equals `Σ|nums[i] − median|` over the window. Computed for all windows in O(n log x) with a sliding-window median using two heaps (max-heap for the lower half, min-heap for the upper half) with lazy deletion, tracking half-sums and half-sizes so each window's cost is `(sum_l − sz_l·med) + (sz_s·med − sum_s)`.

2. **DP** — `D[j][i]` = min ops using `j` non-overlapping equal-blocks within `nums[:i]`, with the running prefix-min `M[j][i] = min_{s≤i} D[j][s] + cost[s]` making each row O(n). Total O(n·k) ≤ 1.5M steps.

**Validation:**
- Both samples pass (8 and 3).
- 800 randomized tests against a brute-force over all k-window combinations (including heavy-duplicate arrays) all match.
- Performance: ~0.2s for n = 10⁵ across x/k extremes (x=2 up to x=6666, k=15).

Bugs found and fixed during testing: wrong half-counts in the cost formula, missing `i >= x` guard in the DP (negative-index wraparound), and a negation mismatch in the lazy-deletion keys for the max-heap.