Done. `solution.py` is complete and verified.

**Approach** (O(N log N), avoids the O(N·M) DP):
1. Build a map of value → sorted list of positions in `A`.
2. Greedily find the **leftmost embedding** of `B` in `A` using `bisect` (if it fails, print `No`).
3. Key insight (proved and stress-tested): there are ≥ 2 embeddings **iff** for some `k`, there's another occurrence of `B[k]` strictly between the greedy positions `i_k` and `i_{k+1}` (or after `i_M` when `k = M`). Intuitively, any second embedding can be transformed into one that differs from the greedy by "shifting one match right", and such a shift exists exactly when a duplicate occurrence sits in that gap.

**Verification:**
- All 3 samples pass.
- 3000+ random small cases matched an O(N·M) capped-counting DP brute force exactly.
- Large worst-case inputs (N = 2×10⁵, including all-identical values and a full-scan "Yes" case) run in ~0.15s.