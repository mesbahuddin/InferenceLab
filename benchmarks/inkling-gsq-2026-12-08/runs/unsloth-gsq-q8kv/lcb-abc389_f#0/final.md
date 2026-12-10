Done. `solution.py` is written and verified.

**Approach** — process all queries together instead of one at a time:
- Sort the Q queries by initial rating X. Because the map x → x+1 (when x ∈ [L,R]) is non-decreasing, the current ratings stay non-decreasing across sorted queries, so the set of queries with L ≤ rating ≤ R is a contiguous index range [j1, j2].
- Maintain the sorted ratings with a lazy-propagation segment tree storing `max` over each segment. For each contest, binary-descent finds the boundaries (first index with rating ≥ L, first index with rating ≥ R+1) and adds 1 to that contiguous range — O(log Q) per contest.
- At the end, point-query each position to get the final rating, mapped back to the original query order.

Complexity: O((N + Q) log Q) total, ~4s for the full constraint size (N=2×10⁵, Q=3×10⁵).

**Verification:**
- All three samples pass byte-for-byte (LF line endings, no trailing newline).
- Randomized small (N=50, Q=100, heavy duplicates) and medium (N=3000, Q=3000) tests match a brute-force reference exactly.
- Edge cases (single contest, queries below/inside/above the range, duplicate ratings) check out.