Done. `solution.py` reads the dice, and for each face value accumulates `count_i(x) * count_j(x)` for every pair of dice, then picks the pair maximizing `num[i][j] / (K_i * K_j)` (the probability the two dice match). Complexity is roughly `O(sum d_x^2)` over values, bounded by ~1e7 — well within limits.

Verified on both samples:
- `samples/1.in` → `0.333333333333` ✓
- `samples/2.in` → `0.666666666667` ✓