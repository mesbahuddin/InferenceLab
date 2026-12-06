Done. `solution.py` is complete:

**Approach:** For dice i and j, the probability of matching is `Σ_v cnt_i[v]·cnt_j[v] / (K_i·K_j)` — the inner product of vectors `u_i[v] = cnt_i[v]/K_i`. So:

1. Parse each die into a dict of face → count, normalized by 1/K (total work O(ΣK_i) ≤ 10⁵).
2. For every pair (≤ C(100,2) = 4950), compute the inner product by iterating over the die with the smaller support and looking up in the other's dict.

This handles duplicates within a die, K_i = 1, and disjoint-support pairs correctly, and the worst case runs in ~0.3s. Verified against both samples and 50 randomized brute-force tests.