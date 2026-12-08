Done. The task is complete.

## Summary

I wrote `solution.py` solving the rating-increment problem efficiently.

**Key insight:** The final-rating function `f(X)` is **non-decreasing** in X. Each contest's step `g(x) = x + [L≤x≤R]` is monotone, and compositions of monotone functions stay monotone. So at every stage, "current rating given start X" (`cnt[X]`) is a monotone array. This means each contest `[L,R]` increments `cnt` on a **contiguous** range of X (those with `cnt[X]` in `[L,R]`).

**Algorithm** (O((N+Q)·log M)):
- Represent `cnt[X]` as a prefix-sum of a difference array `D` (init `D[i]=1`, giving `cnt[X]=X`), stored in a Fenwick tree.
- Per contest: find the contiguous range `[a,b]` where `cnt[X]∈[L,R]` via Fenwick binary-search on prefix sums, then apply `D[a]+=1`, `D[b+1]-=1` (range-increment in O(log M)).
- Per query: answer = prefix-sum `cnt[X]`.
- Boundary care: when `b+1 > M` the decrement is skipped (it's outside the domain and never read), which I verified handles ratings reaching/exceeding 500000.

**Validation:**
- All 3 samples match **exactly** (byte-for-byte, LF endings, no trailing newline — matching the sample format).
- Cross-checked against a brute-force simulator on **500 small random tests + 60 large boundary-stress tests** (ranges near 500000): **0 mismatches**.
- Performance at max constraints (N=2×10⁵, Q=3×10⁵): **~0.88s**, comfortably within limits.

One note: I write output to `sys.stdout.buffer` with explicit `\n` to avoid Windows text-mode `\r\n` translation, and match the samples' no-trailing-newline format.