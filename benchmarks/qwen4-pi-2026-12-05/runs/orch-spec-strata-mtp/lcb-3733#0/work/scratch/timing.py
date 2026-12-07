import random
import sys
import time

sys.path.insert(0, "..")
from solution import Solution

sol = Solution()
N = 500

# Case 1: all-random uniform over 0,1,2
rng = random.Random(1)
random_grid = [[rng.randint(0, 2) for _ in range(N)] for _ in range(N)]
t0 = time.perf_counter()
r1 = sol.lenOfVDiagonal(random_grid)
t1 = time.perf_counter()
print(f"all-random 500x500: {t1 - t0:.4f}s (result {r1})")

# Case 2: checkerboard 0/2 pattern (long alternating diagonals) + 1s on main diagonal
pattern = [[2 if i % 2 else 0 for j in range(N)] for i in range(N)]
for i in range(N):
    pattern[i][0] = 1
t0 = time.perf_counter()
r2 = sol.lenOfVDiagonal(pattern)
t1 = time.perf_counter()
print(f"long-segment pattern 500x500: {t1 - t0:.4f}s (result {r2})")

# Case 3: all 1s (worst case for many starts, short segments)
ones = [[1] * N for _ in range(N)]
t0 = time.perf_counter()
r3 = sol.lenOfVDiagonal(ones)
t1 = time.perf_counter()
print(f"all-ones 500x500: {t1 - t0:.4f}s (result {r3})")