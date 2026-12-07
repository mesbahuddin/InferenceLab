Done. Solution in `solution.py`:

**Approach:** Instead of counting embeddings with O(N·M) DP, note there are ≥2 embeddings iff the **leftmost** and **rightmost** greedy embeddings differ (any embedding lies between them; if unique, both greedies find the same one). Each greedy pass is O(N), so total O(N).

- Greedy scan left→right records positions of the leftmost match of B in A.
- Greedy scan right→left records positions of the rightmost match.
- If no full match exists → `No`; else `Yes` iff position tuples differ.

Verified: matches all 3 samples, passed 2000 randomized tests against a brute-force DP counter, and handles N=200000 in ~0.1s.