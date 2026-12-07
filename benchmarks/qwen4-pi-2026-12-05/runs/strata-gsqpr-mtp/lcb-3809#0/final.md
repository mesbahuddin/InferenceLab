Done. `solution.py` implements:

- Precompute a set for each row of `properties`.
- For each pair (i, j), count distinct common values (smaller set intersected with larger); union them in a DSU if the count ≥ k.
- Return the number of DSU roots.

Complexity is O(n² · m) ≈ 10⁶ worst case — ran a max-size random test in ~7ms. All three samples pass.