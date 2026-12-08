Done. `solution.py` is complete and verified:

- **Approach**: Count occurrences with `Counter`; among values appearing exactly once, pick the maximum and print its label. O(N) time, handles N = 3×10⁵ easily (0.09s on a 300k random input).
- **Sample 1** → `9` ✓
- **Sample 2** → `-1` ✓ (prints `-1` when no unique values exist)