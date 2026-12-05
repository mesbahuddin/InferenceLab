Done. **`solution.py`** is complete and verified.

## Approach

The key insight is that the value pattern (1, then alternating 2,0,2,0...) means a cell's value determines its position parity within any valid segment. So any valid V-shaped segment decomposes as:

1. A straight run anchored at a `1`, moving in direction `d1`, ending at a **pivot** cell
2. At most one clockwise turn at the pivot, continuing in `d2 = clockwise(d1)` with strict alternation

Since the value at the pivot determines the continuation pattern (next must be opposite), the two halves can be computed independently:

- **`cont[d][cell]`** — longest alternating chain (2,0,2,0... or 0,2,0...) starting at `cell` in direction `d`. Computed with simple DP over rows (dependencies always go one row in direction `d`, so a row-order pass suffices).
- **`A[d][cell]`** — longest valid straight segment *ending* at `cell` in direction `d` anchored at a `1`. Also a simple DP over rows.

The answer is `max(A[pivot][d], A[pivot][d] + cont[cw(d)][pivot] - 1)` over all cells and directions (the second term covers the turn, including turning at the start cell itself). Clockwise in screen coordinates is `(dr,dc) → (dc,-dr)`, confirmed by both examples.

## Verification
- ✅ All 4 samples match
- ✅ 3000 random small grids match a brute-force path enumeration
- ✅ 500×500 random grids run in ~0.25s; edge cases (single cell, all 2s, 1-row/column, adversarial long diagonal) handled correctly