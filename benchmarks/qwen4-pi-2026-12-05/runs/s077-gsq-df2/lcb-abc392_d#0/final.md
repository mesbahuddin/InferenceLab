Both samples match (the diff is only the expected files lacking a trailing newline). Worst-case stress test (100 dice × 1000 faces) runs in 0.15s and matches a brute-force check.

Done — `solution.py` in the current folder:

- **Approach**: build an N × V matrix of face counts (V = distinct values, ≤ 10⁵), then `M @ M.T` gives all pairwise "number of matching faces" dot products. The answer is `max G[i][j] / (K_i · K_j)` over pairs. This is fast (BLAS matmul, ~0.15s worst case) since N ≤ 100.
- Handles repeated faces on a die (via per-face accumulation) and has a pure-Python fallback (per-value pair accumulation) if numpy is unavailable.
- Verified against both samples and a randomized brute-force check.