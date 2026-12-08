All tests pass. The solution is complete in `solution.py`.

## Approach

**Key insight:** The per-contest map `x → x + [L ≤ x ≤ R]` is non-decreasing, so if we sort all queries by initial rating X, their ratings stay sorted through the entire simulation. For each contest, the queries it affects form a **contiguous rank range** — the queries whose current rating lies in `[L, R]` — and applying `+1` to that range keeps the array sorted.

**Data structure:** A Fenwick tree over the difference array `d[i] = rank[i] − rank[i−1]`, where the value at rank `i` is the prefix sum. Each contest requires:
1. Two Fenwick binary-lifting descents to find the first rank with value `≥ L` and the first with value `≥ R+1` — each in O(log Q)
2. If that range is non-empty, a `+1` range add (two O(log Q) Fenwick updates, mirrored in a plain `diff` array for the final prefix-sum extraction)

**Complexity:** O((N + Q) log Q) time, O(N + Q) memory.

**Verification:**
- All 3 samples match exactly
- 10 randomized tests against a brute-force simulator: all pass
- Max-size worst-case stress (N=2·10⁵, Q=3·10⁵ with all contests triggering): **0.57s**; large random input: **0.95s** — well within typical time limits.