All checks pass:

- **`solution.py`** — 3D DP where `dp[j][k]` = max coins reaching the current row's cell `j` with `k` robber neutralizations used, rolled row-by-row (O(m·n·3) time, O(n·3) memory).
- Samples: both match (`8`, `40`).
- 500 randomized small grids verified against a brute-force checker.
- 500×500 worst-case random grid runs in ~0.19s, well within time limits.

One bug was caught during testing: the start cell with 0 neutralizations used must still pay a negative value (`dp[0][0] = c`, not `max(0, c)`).