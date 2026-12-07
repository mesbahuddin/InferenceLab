Done. `solution.py` implements the task:

- Converts each row to a set for fast intersection.
- Builds edges where `|set_i ∩ set_j| >= k` and unions them with union-find (with path halving).
- Returns the remaining component count (n minus successful unions).

All 3 samples pass. Complexity is O(n²·m) worst case (~10⁶ ops for n=m=100), well within limits for larger hidden tests.