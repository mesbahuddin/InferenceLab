Done. `solution.py` is written and verified.

**Approach:** The problem decouples per index. For a fixed k, index `i` can be zeroed iff some subset of covering queries among the first k has valve-sum exactly `nums[i]` (eligibility is automatic: with total selected sum equal to `nums[i]`, the remaining value at any selected query is the sum of selected vals from that query onward, which is ≥ that query's `val`). So:

- For each index, scan covering queries in order, maintaining a bitset of reachable sums (big-int shift + mask). The first k where `nums[i]` becomes reachable is that index's minimum k.
- Answer is the max over indices; `-1` if any index is never reachable.

**Verification:**
- All 4 samples pass.
- Brute-forced (DFS over all eligible subsets per query) on 300 random small cases — 0 mismatches.
- Performance: 100 indices / 2000 queries runs in ~0.003 s.