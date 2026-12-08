Done. The solution is in `solution.py`.

## Approach

**Key insight:** Deletions happen in synchronized "rounds" — the bottom row is full exactly when every column has its k-th lowest block resting at the bottom, so round k deletes each column's k-th lowest block.

**Derivation:**
- The lowest block of a column free-falls to the bottom, landing at time `b-1` (height `b`).
- A block is only ever supported by the block directly below it in the same column. Analyzing trajectories shows the k-th block of column x reaches the bottom at time `L(x,k) = max(b[x][k] - 1, D_{k-1})`, where `D_{k-1}` is the previous deletion time (a block resting atop the previous one only drops to the bottom when that one is removed).
- Hence deletion times satisfy `D_k = max(M_k, D_{k-1})` with `D_0 = 1` and `M_k = max_x b[x][k]` — a simple running maximum.
- Total deletions: `K = min` column count. The j-th lowest block of a column dies at time `D_j` if `j ≤ K`, otherwise survives forever.
- Query `(T, A)`: block A exists at time `T+0.5` iff its rank `j` (within its column, from bottom) satisfies `j > K` or `D_j > T`.

**Complexity:** O(N log N + N + Q) — sorting columns, computing M via `O(W·K) ≤ O(N)` work, and O(1) per query.

**Verification:**
- Both provided samples match exactly.
- Stress-tested against a direct step-by-step simulator on 4000 random small cases (including W=1, tall stacks, and later query times): all match.
- Max-size input (N=Q=2×10⁵) runs in ~0.23s.