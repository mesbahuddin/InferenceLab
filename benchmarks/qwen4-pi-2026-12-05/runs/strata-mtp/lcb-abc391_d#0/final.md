Both samples match exactly. Done.

## Summary

**Solution** (`solution.py`): The key insight is that blocks only ever disappear in synchronized "rounds" — when the bottom row is full, one block per column is removed simultaneously.

**Algorithm** (O(N log N + Q)):
1. Group blocks by column, sort each column by height.
2. If any column is empty, the bottom row can never fill → all queries are "Yes".
3. **Round 1**: each column's bottom block lands on the floor at step `Y-1`, so the row clears at step `s₁ = max(Y_min)`.
4. **Round k+1**: just before step `s_k`, each column's next block is either resting at row 2 (on the bottom block) or mid-free-fall at row `Y - (s_k - 1)` — so its row is `r = max(2, Y - s_k + 1)`. After the removal at step `s_k`, it lands on the floor at step `s_k + r - 2`, hence `s_{k+1} = s_k + max(r) - 1`.
5. If any column runs out of blocks, no further removals ever occur.
6. A block exists at time `T+0.5` iff its removal step is `> T` or it's never removed.

Total work across all rounds is bounded by N (each round removes one block per column), verified with 3000+ randomized stress tests against a cascade-physics brute-force simulator (the problem's bottom-to-top processing means falling cascades within a column), plus max-scale performance tests (~0.2s for N=Q=2×10⁵).