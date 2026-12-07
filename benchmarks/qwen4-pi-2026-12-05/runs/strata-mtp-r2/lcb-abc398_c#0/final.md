Both samples match (the only diff is the expected files lacking a trailing newline). 

**solution.py** — counts occurrences with `Counter`, then picks the label with the largest unique value; prints `-1` if none. Runs in O(N), which handles N up to 3×10⁵ easily.