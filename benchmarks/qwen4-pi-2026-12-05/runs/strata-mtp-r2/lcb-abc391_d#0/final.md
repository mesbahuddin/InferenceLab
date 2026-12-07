Done. **`solution.py`** is complete and verified.

## Approach

**Key insight:** When the bottom row fills, exactly one block is removed from *every* column simultaneously (the bottom block of each column). So removals happen in lockstep "rounds", and each column's blocks reach the bottom in sorted-Y order.

Derivation of removal times:
- `M_k` = the time-step of the k-th removal round: `M_k = max(M_{k-1} + 1, Ymax_k)`, where `Ymax_k` = max Y among the k-th (sorted) block of each column, `M_0 = 0`.
- Let `R` = minimum block count over the W columns (0 if any column is empty → no removals ever).
- A block that is the j-th lowest in its column is removed at time `M_j` if `j ≤ R`, otherwise never.
- Query `(T, A)` → **Yes** iff `j > R` or `T < M_j` (block exists at `T+0.5` iff removal step hasn't happened yet).

**Complexity:** O(N log N + W·R + Q) — well within limits (verified ~0.23s at N=Q=2×10⁵).

**Verification:**
- Both provided samples match exactly.
- Cross-checked the mathematical model against a direct time-step simulator on 300 random grids — all matched.