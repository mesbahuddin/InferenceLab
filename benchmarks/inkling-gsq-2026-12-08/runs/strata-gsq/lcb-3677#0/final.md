Done. `solution.py` is written and passes both samples and a 500×500 random benchmark (~0.18 s).

**Approach** — DP over `(i, j, k)` where `k` = number of robbers neutralized so far (0–2):
- `dp[k][i][j]` = max coins reaching cell `(i, j)` with exactly `k` neutralizations.
- Positive cell: `dp[k][i][j] = max(dp[k][i-1][j], dp[k][i][j-1]) + coins[i][j]`.
- Negative cell: either let the robber steal (`best + coins[i][j]`, same `k`) or neutralize (`max(dp[k-1][i-1][j], dp[k-1][i][j-1]) + 0`, requires `k >= 1`); take the max.
- Answer: `max` over `k = 0,1,2` at `(m-1, n-1)` (handles "at most 2").

Complexity: O(m·n·3) time and space, well within limits for m, n ≤ 500.

Verification:
- Sample 1: 8 ✓, sample 2: 40 ✓
- Cross-checked against a second, differently-structured brute-force DP on 200 small random grids (1–6 cells) — no mismatch
- Random 500×500 grid runs in ~0.18 s