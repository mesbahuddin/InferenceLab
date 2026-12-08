All checks pass. Summary:

**`solution.py`** — memoized DFS approach:
- Starting from every `1` cell, DFS extends along each of the 4 diagonal directions, requiring the next cell to match the sequence `1 → 2 → 0 → 2 → 0 → ...`.
- A single clockwise 90° turn is allowed once per path (direction cycle SE → SW → NW → NE), tracked via a `turned` flag.
- Memoization on `(row, col, direction, turned)` makes it **O(n·m)** states — each solved in O(1).

Verification:
- ✅ All 4 samples match expected output
- ✅ 300 random grids (up to 6×6) match a brute-force enumerator exactly
- ✅ Worst-case 500×500 inputs run in ~0.1–0.2s; deep ~1000-cell chains handled with raised recursion limit