Done. `solution.py` implements the task:

- Reads `N M`, sequence `A`, sequence `B`.
- Greedily finds the leftmost subsequence matching `B` (earliest positions). If it fails → `No`.
- Greedily finds the rightmost subsequence matching `B` (latest positions).
- If the two position sequences differ, the two greedy subsequences are distinct → `Yes`; otherwise every subsequence must equal that position sequence → `No`.

Complexity is O(N + M) time. Verified against the three samples and 300 random small inputs against brute force (all matched).