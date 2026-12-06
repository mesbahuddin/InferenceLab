Done. `solution.py` is complete and works:

**Approach:** For each die, build a dictionary of face-value → count. For each pair of dice, the probability of matching is Σ(count_i(v)·count_j(v)) / (K_i·K_j) over common values. Iterate over the smaller dictionary per pair.

- **Correctness:** Both samples match exactly (`0.333333333333333` and `0.666666666666667`).
- **Efficiency:** Worst case is O(N · ΣK_i) ≈ 5·10⁶ dictionary operations for N=100 and ΣK_i=10⁵ — a stress test with 100 dice × 1000 faces ran in ~0.23s.