Done. `solution.py` is written and verified.

**Approach**
- For each segment start `s`, compute the minimum operations to make `nums[s:s+x]` all equal — the minimizer is a median of the window, and `sum|a_j - v|` is computed in O(log) per window via two Fenwick trees (count + sum over compressed values) supporting sliding-window add/remove.
- Then DP over segments: `dp_t[s]` = min cost for `t` non-overlapping subarrays with the last one starting at `s`, using a running prefix minimum over previous starts (`s' <= s - x`). O(n·k), with k ≤ 15.

**Verification**
- Both samples in `samples/samples.json` pass (8 and 3).
- Matched a brute-force enumeration (300 random small cases).
- Large case (n=10⁵, k=15) runs in ~0.5s.

Note the "at least k" wording reduces to exactly k: any array feasible for k subarrays is a candidate, and requiring more subarrays only restricts feasibility, so the minimum over ≥k equals the minimum over k — the DP covers it.