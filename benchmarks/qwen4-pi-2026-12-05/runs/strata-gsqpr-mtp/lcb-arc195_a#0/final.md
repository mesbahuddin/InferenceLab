Done. The solution is in `solution.py`.

**Approach:** The number of matching subsequences is ≥ 2 if and only if the greedy leftmost match and the greedy rightmost match (both found in O(N+M)) occupy different positions. If the two extremal matchings coincide, no other matching can exist, so the match is unique.

**Implementation:**
- Greedily match `B` left-to-right through `A`, recording positions.
- Greedily match `B` right-to-left through `A`, recording positions.
- If either greedy fails → `No`; if the position lists differ → `Yes`, otherwise `No`.

**Verification:**
- All 3 samples pass.
- 500 randomized tests against a brute-force counter match exactly (this caught a real bug in my first version, which I fixed — the right-greedy scan needed to decrement past a match).
- Runs in ~0.07s on N = 2×10⁵ worst-case inputs.