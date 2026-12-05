Done. `solution.py` implements the solution using sets + union-find:

- Converts each property list to a set (dedupes),
- Edge between i and j iff `|set(i) ∩ set(j)| >= k`,
- Union-find over all pairs, returns the number of distinct roots.

All three samples in `samples/samples.json` pass (3, 1, 2). Complexity is O(n² · m), fine even for larger hidden inputs.