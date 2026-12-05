Done. Summary of the solution in `solution.py`:

**Approach:** DP over cells with state `cell[k]` = max profit reaching a cell using at most `k` neutralizations (k ∈ {0,1,2}).
- For each cell, the best predecessor comes from the cell above or the left, using prefix-maxima over the `k` dimension for O(1) lookups.
- If the cell value is negative, an extra transition neutralizes the robbery: `cell[k] = max(cell[k], best_predecessor_at_most_(k-1))` (no coin gain there).
- The start cell is handled specially (its negative value can also be neutralized into bucket `k=1`).
- Rolling rows keep memory O(n).

**Verification:**
- Both samples pass (8, 40)
- 3000 random small grids match an exhaustive brute-force reference
- 500×500 grid runs in ~0.19s, well within typical time limits (O(m·n) time)