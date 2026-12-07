Done. `solution.py` is complete and verified (the diff only shows the expected file lacks a trailing newline; contents match exactly, as confirmed earlier).

## Summary

**Problem analysis:** Each column is an independent stack; blocks settle in order of initial Y. The bottom row becomes fully filled for the k-th time exactly when every column's k-th lowest block has reached the bottom row — at which point all rank-k blocks are removed at time F_k + 1.

**Key derivation:**
- The rank-j block of column x (height y) cannot reach the bottom row before the (j−1)-th removal (time C_{j−1} = F_{j−1}+1), after which it free-falls: it arrives at `max(C_{j−1}, y−1)`.
- So `F_1 = M_1 − 1` and `F_j = max(F_{j−1} + 1, M_j − 1)`, where M_j is the maximum j-th Y over all columns.
- Total removals K = minimum blocks per column (once the smallest column empties, the row can never fill again).
- Block A of rank k exists at time T+0.5 ⟺ `k > K` (never removed) or `T ≤ F_k` (removal happens at F_k + 1 > T + 0.5... i.e., T < C_k).

**Complexity:** O(N log N) for sorting + O(W·K) ≤ O(N) for the F array + O(Q) queries — runs in ~0.2 s on max-size inputs (verified with generated worst cases: W=1 with N=2·10⁵ chain, and W=400 with random heights).

**Verification:** Matches both samples exactly, and passed 3000 randomized stress tests against a brute-force step-by-step simulator (covering edge cases like empty columns, K=0, blocks already on the bottom row at time 0).