Done. `solution.py` is written and verified:

- **Approach**: Greedily compute the leftmost matching subsequence (positions) from the start of A and the rightmost from the end. If either fails, print `No`. Otherwise, if the leftmost and rightmost position tuples differ, the two are distinct subsequences → `Yes`; if they're identical, every matching subsequence must occupy the same positions → unique → `No`.
- **Complexity**: O(N) time, O(M) memory.

Verification:
- All 3 samples in `samples/` produce the expected outputs.
- A brute-force check (counting matching subsequences on 300 random small inputs) confirms the solution matches exhaustive counting.