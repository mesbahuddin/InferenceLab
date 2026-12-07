The task is complete. Here's a summary:

## Solution

**`solution.py`** implements a DP over `(row, col, neutralizations_used)`:

- **State**: `dp[i][j][k]` = max profit reaching cell `(i,j)` having used **at most** `k` neutralizations (`k ∈ {0,1,2}`).
- **Transitions** at each cell `(i,j)` with `c = coins[i][j]`:
  - *Don't neutralize*: `max(prev[j][k], cur[j-1][k]) + c`
  - *Neutralize* (only helps when `c < 0`, but allowed generally — `max` discards wasteful uses): `max(prev[j][k-1], cur[j-1][k-1]) + 0`
- **Start cell** `(0,0)` is handled specially: `dp[0][0][0] = c`, `dp[0][0][1] = dp[0][0][2] = max(c, 0)` (can neutralize a robber there).
- **Answer**: `dp[m-1][n-1][2]`.

### Complexity
- **Time**: `O(m·n·3)` = `O(m·n)` — the 500×500 worst case runs in ~0.13s.
- **Space**: `O(n)` via rolling rows.

### Verification
- ✅ Both `samples/samples.json` cases pass (8 and 40).
- ✅ 2000 randomized small grids match an independent brute-force path enumerator (0 mismatches).
- ✅ Edge cases: single negative cell → `0` (neutralized), single positive → itself, all-negative row/col.
- ✅ Handles negative total profit (the problem explicitly allows it).