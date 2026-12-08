All tests pass. The solution is complete in `solution.py`:

**Approach** (O(N log N)):
1. Build position lists of each value in A.
2. Compute `L[k]` — the end position of the greedy leftmost match of `B[1..k]` (if it fails, answer is `No`).
3. Compute `R[i]` — smallest `j` such that `B[j..M]` is a subsequence of `A[i..N]` (right-to-left greedy).
4. **Key insight**: a second matching exists iff, for some `k`, the first occurrence `q` of `B[k]` strictly after `L[k]` still allows the rest to match, i.e. `R[q+1] ≤ k+1` (then `B` matches twice: greedy vs. one rerouted through `q`). Since `R` is non-decreasing, checking only the first such occurrence per `k` suffices.

Verification:
- All 3 samples produce the expected output (`Yes`, `No`, `No`)
- 20,000 randomized stress tests against an exact-count DP brute force: all match
- Max-size inputs (N = 2×10⁵) run in ~0.15s