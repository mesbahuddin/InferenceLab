Both samples pass. The solution uses a `Counter` for O(N) time, keeping bytes keys to avoid unnecessary int conversions.

**Delivered:** `solution.py` — counts occurrences of each integer, then picks the person with a unique value having the largest integer (prints `-1` if none exists). Sample tests match expected outputs.