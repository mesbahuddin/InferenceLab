Done. `solution.py` is complete and verified:

**Approach:** For each pair of dice (i, j), the probability of matching is `Σ_v count_i[v]·count_j[v] / (K_i·K_j)`. I precompute a value→count dictionary per die (total O(ΣKᵢ)), then for each of the ≤ C(100,2)=4950 pairs iterate over the faces of the smaller die and look up counts in the other die's dictionary — total work is bounded by N·ΣKᵢ ≈ 10⁷ in the worst case.

**Verification:**
- Sample 1 → `0.333333333333333` ✓
- Sample 2 → `0.666666666666667` ✓
- 200 randomized stress tests vs. brute force: all passed ✓
- Max-size input (N=100, 10⁵ faces total): runs in ~0.17s ✓