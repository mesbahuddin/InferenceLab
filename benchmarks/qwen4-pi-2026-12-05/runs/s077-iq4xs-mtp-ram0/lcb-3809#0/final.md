Done. `solution.py` implements the graph with a Union-Find:

- Converts each row to a set for O(m) intersection computation.
- Builds edges only where `intersect >= k`, using union-find to merge nodes.
- Counts distinct roots at the end.

Complexity is O(n² · m) with small set operations — trivially fast for n, m ≤ 100 hidden tests. All three samples pass.