Done. `solution.py` contains the completed `Solution` class.

**Approach:** DP over cells with state = number of robbers neutralized so far (0–2). `dp[k][j]` holds the best total coins reaching the current cell with exactly k neutralizations used. Each cell tries:
- not neutralizing: gain the cell value (possibly negative)
- neutralizing (only if the cell holds a robber and k < 2): gain 0, move to state k+1

Rolling previous/current rows keep memory at O(3·n). Time is O(m·n·3·2) ≈ 1.5M operations for 500×500 (~0.12s).

**Verification:**
- Both samples in `samples/samples.json` pass (8 and 40)
- 200 randomized small grids match a straightforward full-state DP
- A random 500×500 grid runs in 0.12s