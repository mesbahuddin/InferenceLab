Done. `solution.py` implements the solution using sets + union-find:

- Converts each `properties[i]` to a `set` (dedup, since `intersect` counts distinct integers).
- For each pair `i < j`, adds an edge if `|set_i ∩ set_j| >= k`.
- Union-find tracks connectivity; returns the number of distinct roots.

This is O(n² · m) (n ≤ 100, m ≤ 100), well within limits even for larger hidden tests. All three samples in `samples/samples.json` pass.