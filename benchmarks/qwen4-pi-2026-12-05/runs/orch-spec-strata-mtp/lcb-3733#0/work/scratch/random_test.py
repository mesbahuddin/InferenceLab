import random
import sys

sys.path.insert(0, "..")
from solution import Solution
from brute import brute_len

rng = random.Random(12345)
sol = Solution()
mismatch = 0
N = 400
for t in range(N):
    n = rng.randint(1, 7)
    m = rng.randint(1, 7)
    mode = rng.random()
    if mode < 0.4:
        # heavy 2s and 0s, few 1s -> long segments
        grid = [[rng.choice([0, 0, 2, 2, 2, 1]) for _ in range(m)] for _ in range(n)]
    elif mode < 0.7:
        # structured: checkerboard of 0/2 plus a few 1s
        grid = [[0 if (i + j) % 2 == 0 else 2 for j in range(m)] for i in range(n)]
        for _ in range(rng.randint(1, 3)):
            grid[rng.randrange(n)][rng.randrange(m)] = 1
    else:
        grid = [[rng.randint(0, 2) for _ in range(m)] for _ in range(n)]
    a = sol.lenOfVDiagonal(grid)
    b = brute_len(grid)
    if a != b:
        mismatch += 1
        print(f"MISMATCH trial {t}: solution={a} brute={b}")
        for row in grid:
            print(row)
print(f"Done: {N} random grids, {mismatch} mismatches")