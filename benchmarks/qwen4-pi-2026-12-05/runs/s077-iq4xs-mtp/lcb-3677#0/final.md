Done. `solution.py` implements the classic DP:

**Approach:** `dp[i][j][k]` = max coins at cell `(i, j)` having neutralized `k` robbers (k ∈ {0,1,2}). Transitions from the top/left neighbor; on a negative cell you either pay it (`v + coins`), or, if `k > 0`, spend a neutralization to gain 0 there (`dp[...][k-1]`). Space is reduced to two rows (O(n) memory), time is O(m·n).

**Validation:**
- Both samples pass (8, 40).
- 1000 random small grids match a brute-force reference.
- A 500×500 grid solves in ~0.2 s, well within limits.

One key subtlety caught during testing: neutralizing a robber cell yields **0 coins** from that cell, not the original (negative) value — including the start cell case.