Done. The solution is in `solution.py`.

**Approach** (O((N+M) log N)):
1. Build sorted position lists of each value in A.
2. Greedily match B left-to-right to get earliest positions `p[0..M-1]` (if no match exists → `No`).
3. Greedily match B right-to-left: `L[k]` = latest position such that `B[k..M-1]` can still be matched in `A[L[k]..]`.
4. There are ≥2 matchings iff for some `k`, B[k] has an alternative occurrence `q ≠ p[k]` with `p[k-1] < q ≤ L[k+1]` (a different prefix end still allows the prefix to match, and the suffix can still match after `q`). Count such occurrences per `k` with binary search; if any count ≥ 2 → `Yes`.

**Verification:**
- All 3 sample tests pass (outputs match exactly; expected files just lack trailing newlines).
- 3000 random cases cross-checked against a brute-force DP counter: all pass.
- Large worst-case inputs (N=2·10⁵, including all-identical values and no-match cases) run in ~0.1–0.2s.