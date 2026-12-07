Done. `solution.py` implements an O((N+M) log N) algorithm:

**Approach:**
- Store sorted position lists of each value in A (`dict value → positions`, 1-indexed).
- Compute `pre[j]` = greedy leftmost end position of a match of B[1..j] (0 for empty prefix). If any level fails, print `No`.
- Compute `suf[j]` = greedy rightmost start position of a match of B[j..M] (N+1 for empty suffix).
- A position `p` can be the j-th element of *some* full match iff `pre[j-1] < p < suf[j+1]`. Two distinct matching subsequences exist iff some j has ≥ 2 such usable positions (two matches through different `p` at level j are distinct; conversely two distinct matches must differ at some j).
- For each j, count usable positions in `pos[B[j]]` within the open interval via binary search; print `Yes` if any j has ≥ 2.

**Verification:**
- All 3 samples pass.
- 500 randomized tests match a brute-force DP (counting subsequences capped at 2) — zero mismatches.
- Worst-case inputs (N=M=200,000, all-same values, no-match, reverse permutation) all run in ~0.15s.