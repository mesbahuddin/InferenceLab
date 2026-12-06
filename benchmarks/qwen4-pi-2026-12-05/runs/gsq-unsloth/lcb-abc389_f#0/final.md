Done. The task is complete — `solution.py` is in the working folder.

## Solution summary

**Problem:** Simulate N rating-increment contests (rating +1 if in `[L_i, R_i]`) and answer Q queries about the final rating.

**Approach — lazy segment tree over initial ratings:**
- Maintain an array `r` where `r[x-1]` is the current rating of a token starting at rating `x` (values 1..500000).
- Key insight: `r` is always **sorted** (each contest applies a monotone map pointwise), so the tokens affected by a contest are a **contiguous index range** — the positions whose values lie in `[L_i, R_i]`.
- Each contest: descend the tree using node max/min to find the first index with value ≥ L and the last with value ≤ R (pushing lazy tags along the way), then range-add +1 on that index range. O(log V) per contest.
- After all contests, push all pending lazies down and answer each query in O(1).

Total: **O((N + Q) log V)**, plus fast bulk IO.

**Verification:**
- All 3 samples match exactly.
- 300 small random stress tests vs. a brute-force simulator: all pass (this caught two bugs: a wrong level-by-level tree build and a missing guard when no token has value ≤ R).
- Worst-case large inputs (N=2·10⁵, Q=3·10⁵, adversarial wide intervals): runs in ~3.5 s, and output invariants (monotonicity in X, `0 ≤ F(x) − x ≤ N`) hold.