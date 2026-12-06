Done. Summary of the work:

**Approach**: DP over cells with state `(i, j, k)` where `k` = number of robbers neutralized (0–2). At each cell:
- Non-negative cell: add its value.
- Negative cell: either get robbed (`best + c`) or, if `k < 2`, neutralize (keep `best`, increment `k`).

Uses rolling rows (`dp` → `ndp`) for O(n) space, O(m·n) time.

**Bugs found and fixed during testing** (caught by differential testing against path-enumeration brute force):
1. Row 0 was never seeded from initialization (everything was `-inf`).
2. First-column cells `coins[i][0]` weren't added to their own value.
3. A robbed start cell was initialized to `0` instead of the negative coin value.

**Validation**:
- Both samples pass (8, 40).
- 1000 randomized grids (including extreme ±1000 values) match brute force exactly.
- 500×500 grid runs in ~0.11s — well within time limits.