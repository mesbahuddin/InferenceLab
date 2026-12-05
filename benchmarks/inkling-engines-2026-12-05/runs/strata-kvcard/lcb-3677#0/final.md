Done. `solution.py` is complete and verified.

**Approach** — dynamic programming with "at most k neutralizations" semantics (k = 0, 1, 2). `prev_row[j][k]` = best total coins reaching cell (i, j) using at most k neutralizations. At each cell:
- Non-negative cell: `arr[k] = base + v`
- Negative cell: take the hit (`base + v`), or neutralize (`arr[k] = base` from budget k−1, using one more neutralization)
- Predecessors: above and left; answer is the max over k at the bottom-right cell.

**Verification:**
- Both samples pass (8 and 40)
- 500 random small grids match a brute-force path enumerator
- 500×500 grid runs in ~0.12s