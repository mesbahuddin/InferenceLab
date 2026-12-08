Done. `solution.py` contains a completed DP solution:

- **Approach**: Rolling 1D DP where `dp[j][k]` = max coins at the current row, column `j`, with `k` robber-neutralizations used (0–2). Each cell transitions from above/left with two options for negative cells: pay the loss or spend a neutralization.
- **Complexity**: O(m·n) time, O(n) space — handles 500×500 hidden tests in ~0.18s.
- **Verified**: Both samples pass, and results match an exhaustive path-enumeration brute force on 3000 random small grids (along the way I caught and fixed a bug where the start cell's options weren't both represented).