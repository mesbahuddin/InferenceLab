Done. The solution is in `solution.py`.

**Approach:** Since each operation `WA → AC` keeps length fixed and strictly decreases the number of `W`'s, the process terminates. Instead of rescanning, I scan the string once while maintaining the reduced string on a stack, and a min-heap of candidate positions `i` where `stack[i] == 'W'` and `stack[i+1] == 'A'`. After each character is appended, I repeatedly pop the smallest candidate, validate it (skipping stale entries), apply the replacement, and push a possible new candidate at `i-1` (the left neighbor may now form a new `WA`). This processes the leftmost occurrence first, matching the spec. Stale entries are skipped by validation, so the total work is `O(n log n)`.

**Verification:**
- Matches all three samples.
- Matches a brute-force simulator on 3000 random small strings.
- Runs in ~0.06 s on 3×10^5-character inputs with no remaining `WA`.