Done. `solution.py` is written and all 3 samples pass.

Approach: convert each property list to a `set` (distinct values), then for every pair `(i, j)` compute the intersection size; if it's `>= k`, union the two nodes via union-find. The number of connected components is the number of distinct roots. Complexity is O(n² · m) with small n (≤100), easily efficient for the hidden tests.