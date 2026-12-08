Done. `solution.py` implements the graph via union-find:

- Pre-computes a `set` for each row.
- For each pair, computes the intersection size (checking the smaller set first); unions nodes when `>= k`.
- Returns `n` minus successful unions.

Complexity is O(n²·m) worst case (~10⁶ ops for the max constraints), which easily fits the time limit. All three samples pass.