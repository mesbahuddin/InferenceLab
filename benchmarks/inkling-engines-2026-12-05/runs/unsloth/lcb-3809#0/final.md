Done. `solution.py` contains the completed `Solution` class:

- Builds a distinct-value set per property row.
- Edge between i and j if `|set(i) ∩ set(j)| >= k` (distinct integers).
- Counts connected components via iterative DFS.

Complexity: O(n² · m) for edges plus O(n²) for DFS — fine for n ≤ 100, and efficient even for larger hidden inputs.

All 3 samples pass (3, 1, 2).