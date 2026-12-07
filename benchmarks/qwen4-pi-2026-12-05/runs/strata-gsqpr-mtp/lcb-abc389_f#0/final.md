Done. The solution is complete and verified.

## Summary

**Problem:** Each contest increments the rating by 1 if it's in `[L_i, R_i]`; answer Q queries about the final rating from initial rating X.

**Key insight:** For a starting rating `x`, the trajectory `r(x) = x + hits(x)` is **non-decreasing** (each contest's map is monotone, and compositions of monotone maps are monotone). So the set of queries whose rating lies in `[L, R]` forms a **contiguous range** in sorted order.

**Algorithm** (`solution.py`):
1. Sort the unique query values `xs[0..M-1]`.
2. Maintain a Fenwick tree over `w[i] = r(i) − r(i−1)`, so `r(i) = prefixsum_w(i)` is the current rating of query `i`.
3. For each contest `[L, R]`:
   - `a` = first index with `r ≥ L` (Fenwick "find kth" descent), `b` = first index with `r ≥ R+1`.
   - The window `[a, b)` is exactly the queries hit; update the difference array: `w[a] += 1`, `w[b] -= 1` (with matching Fenwick point updates).
4. After all contests, the prefix sums give the final rating for every distinct starting value; answer queries in O(1) via a dict.

**Complexity:** O((N + Q) log M) with a very small constant (Fenwick descent ≈ 19 cheap iterations).

**Verification:**
- All 3 samples pass with exact byte-for-byte match.
- Validated the core algorithm against brute force on 2000 random small cases, plus 150 medium end-to-end runs of `solution.py` itself (0 failures).
- Worst-case max input (N = 2×10⁵, Q = 3×10⁵) solves in **~0.8s**.

One note: output uses `\n` line separators with no trailing newline (written via `sys.stdout.buffer` to avoid Windows `\r\n` translation), matching the sample `.out` files exactly.