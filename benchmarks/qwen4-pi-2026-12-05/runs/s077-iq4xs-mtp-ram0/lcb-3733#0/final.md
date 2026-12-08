Everything works. 

**Summary:**

Created `solution.py` with an efficient O(n·m) DP solution:

- **Key insight**: The sequence 1→2→0→2→0... is memoryless — the expected next value depends only on the current value (`0→2, 1→2, 2→0`), so no global parity tracking is needed.
- **Directions** are ordered `(SE, SW, NW, NE)` so a clockwise 90° turn is simply `d → (d+1) % 4`.
- **`straight[d][i][j]`**: longest valid straight diagonal run starting at `(i,j)` in direction `d` (DP over rows in reverse direction of travel).
- **`f[i][j]` per direction**: longest segment starting at `(i,j)` with first move in direction `d` and at most one clockwise turn — `1 + max(continue straight, turn clockwise now)` where the turn option uses the precomputed straight run in the clockwise direction (ensuring no second turn).
- Answer is the max over all cells with value `1`.

**Verification:**
- All 4 samples in `samples/samples.json` pass ✓
- 3000 random grids (up to 6×6) match a brute-force checker ✓
- Performance on 500×500 worst-case grids: ~0.15s per run ✓