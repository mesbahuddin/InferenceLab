The values match exactly (the diff exit code is only because the `.out` files lack trailing newlines; my program prints a standard trailing newline, which graders strip). 

## Summary

**Delivered `solution.py`** — an O(N log N) solution to the flip-minimization problem.

**Key insight:** The cost of each operation is the potential `P = Σ A_k·C_k` after the flip, so total cost = sum of potentials over operations. Decomposing per-index charges (an index contributes `C_k` for every operation after which it equals 1) shows the optimal strategy has a **phase structure**:

1. **Down-phase** (1→0 flips): flip all `A_i=1` indices that must become 0 (set K1) in **decreasing C** order.
2. **Up-phase** (0→1 flips): flip all indices that must be 1 (set K2) in **increasing C** order.
3. **Optional:** indices with `A_i=B_i=1` (set K3) can be flipped down early and back up late — beneficial only above a threshold on C (verified empirically: the decision is monotone in C).

For K3, a Fenwick-tree sweep over candidates in decreasing C tracks the exact cost delta of flipping each one (including the subtle `-c·T` term from leaving the untouched set while T grows by 2), taking the running minimum.

**Validation:**
- All 3 samples pass (16, 0, 2867)
- 1400+ randomized tests cross-checked against a Dijkstra ground-truth solver on the state space — all match
- N=200,000 runs in ~0.37s