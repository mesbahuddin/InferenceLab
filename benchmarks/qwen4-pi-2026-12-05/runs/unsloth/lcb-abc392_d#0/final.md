Done. **`solution.py`** solves the problem:

**Approach:**
- Build a `Counter` of face values for each die.
- For every pair of dice (N ≤ 100 → ≤ 4950 pairs), compute Σ count_i(v)·count_j(v) by iterating over the smaller counter and using `dict.get` on the other. The match probability is that sum divided by K_i·K_j.
- Print the maximum over all pairs.

**Complexity:** O(Σ K_i + N² · min-distinct-faces) ≈ ~5M dict lookups worst case, runs in ~0.3s.

Both samples pass (within 10⁻⁸), and stress tests at the constraint limits are fast.