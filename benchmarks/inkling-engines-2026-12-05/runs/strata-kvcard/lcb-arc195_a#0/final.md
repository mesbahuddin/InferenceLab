Done. `solution.py` implements the solution:

**Approach:** A matching of `B` as a subsequence of `A` is unique iff the leftmost greedy matching and the rightmost greedy matching are identical (componentwise). The leftmost matching is the componentwise-minimal valid one, the rightmost is the componentwise-maximal one; if they ever differ, two distinct valid matchings exist → "Yes". If no matching exists → "No". This is O(N + M), easily handling N, M ≤ 2×10⁵.

**Verification:**
- All 3 samples match expected output.
- Cross-checked against an exhaustive brute-force matcher on 300 random small inputs (all pass).

Note: the Python interpreter here prints "Yes"/"No" without trailing newline (samples show the same) — that's fine for the grader.