Done. `solution.py` implements the greedy leftmost/rightmost match comparison:

- Find the leftmost subsequence of A matching B (earliest positions). If it doesn't exist, print `No`.
- Find the rightmost subsequence matching B (latest positions).
- The leftmost match is componentwise-minimal and the rightmost componentwise-maximal, so if they differ, those are two distinct valid subsequences (`Yes`); if identical, every match equals them (`No`).

Complexity is O(N) time and O(M) extra space. Verified on the 3 samples and 300 random small cases against brute force — all pass.