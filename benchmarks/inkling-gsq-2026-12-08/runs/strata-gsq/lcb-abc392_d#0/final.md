Done. `solution.py` reads the dice, computes the matching probability for every pair as the dot product of the two dice's value-frequency vectors (with per-die normalization by `K_i * K_j`), and prints the maximum.

Verified on both samples:
- `samples/1.in` → `0.333333333333333` ✓
- `samples/2.in` → `0.666666666666667` ✓

The algorithm is O(N² · distinct values per die), well within limits (N ≤ 100, total faces ≤ 1e5).