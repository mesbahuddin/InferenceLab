Done. `solution.py` implements the DP:

**Approach:** For each cell `(i, j)`, track `dp[k]` = maximum profit to reach that cell having neutralized `k` robbers (k ∈ {0, 1, 2}), with the cell's value already applied. Transition from the top/left neighbors:
- If `coins[i][j] >= 0`: add it to all `dp[k]`
- If `coins[i][j] < 0`: either take the hit (`dp[k] + c`) or spend a neutralization charge (`dp[k] → dp[k+1]`, value 0)

The start cell is handled specially (gaining or neutralizing if it's a robber), and the answer is `max(dp[0..2])` at `(m-1, n-1)`. Uses only two rows of state, so it's O(m·n) time and O(n) space.

**Verification:**
- Both samples pass (8 and 40)
- Matched a path-enumeration brute force on 500 random grids (this caught a subtle case: the robot must be able to *choose* whether to neutralize, not use charges greedily)
- 500×500 random grid runs in ~0.15s, well within any reasonable time limit