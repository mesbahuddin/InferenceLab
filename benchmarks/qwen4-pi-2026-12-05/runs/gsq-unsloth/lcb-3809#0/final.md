The solution is complete and working. Summary:

**Approach** (`solution.py`):
1. Convert each property array to a `set` so intersections (`sets[i] & sets[j]`) are computed in O(m) using C-level set ops.
2. Use **Union-Find** (disjoint set union) with path compression + union by rank to merge connected nodes.
3. For each pair `(i, j)`, union them when they share ≥ `k` distinct integers.
4. Count distinct roots → number of connected components.

**Verification:**
- All 3 sample tests pass (outputs 3, 1, 2).
- Worst case (n=100, m=100) runs in ~7ms, well within any time limit — the O(n²·m) bound (~10⁶ ops) is comfortable since `properties[i][j] ≤ 100`.

`intersect` is effectively `len(set(a) & set(b))`, and the Union-Find gives near-O(1) amortized merges, so the whole thing is efficient even for the densest inputs in the hidden tests.