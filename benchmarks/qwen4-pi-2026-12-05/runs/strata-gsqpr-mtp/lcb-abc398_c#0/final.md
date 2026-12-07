Both samples pass:
- Sample 1 → `9` ✓
- Sample 2 → `-1` ✓

`solution.py` counts occurrences with `Counter` (O(N)) and picks the person with the largest value among those occurring exactly once, printing `-1` if none exists — efficient enough for N up to 3×10⁵.