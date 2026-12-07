import json
import random
import time
from typing import List

from solution import Solution

sol = Solution()
fails = 0

# 1) Samples
with open("samples/samples.json") as f:
    samples = json.load(f)
for idx, s in enumerate(samples):
    args = [json.loads(line) for line in s["input"].strip().splitlines() if line.strip()]
    expected = json.loads(s["output"])
    got = sol.maximumAmount(*args)
    ok = got == expected
    if not ok:
        fails += 1
    print(f"Sample {idx}: {'PASS' if ok else 'FAIL'} expected={expected} got={got}")


# 2) Extra fixed cases
def check(grid, expected, name):
    global fails
    got = sol.maximumAmount(grid)
    ok = got == expected
    if not ok:
        fails += 1
    print(f"{name}: {'PASS' if ok else 'FAIL'} expected={expected} got={got}")


check([[-5]], 0, "1x1 [[-5]]")
check([[-1, -2, -3]], -1, "[[-1,-2,-3]]")

# 3) Brute force comparison on small random grids
def brute(coins: List[List[int]]) -> int:
    m, n = len(coins), len(coins[0])
    from functools import lru_cache

    @lru_cache(None)
    def go(i, j, k):
        # at most k neutralizations remaining, exact path sum
        best = None
        v = coins[i][j]
        opts = [v]  # pay robbery / gain
        if k > 0:
            opts.append(0 if v < 0 else v)  # neutralize (no effect on non-negative)
        for o in opts:
            if i == m - 1 and j == n - 1:
                total = o
            else:
                total = None
                subs = []
                if i + 1 < m:
                    subs.append(go(i + 1, j, k - (1 if (coins[i][j] < 0 and o == 0 and v < 0) else 0)))
                if j + 1 < n:
                    subs.append(go(i, j + 1, k - (1 if (coins[i][j] < 0 and o == 0 and v < 0) else 0)))
                total = o + max(subs)
            if best is None or total > best:
                best = total
        return best

    return go(0, 0, 2)


random.seed(42)
for case in range(300):
    m = random.randint(1, 4)
    n = random.randint(1, 4)
    grid = [[random.randint(-10, 10) for _ in range(n)] for _ in range(m)]
    exp = brute(grid)
    got = sol.maximumAmount(grid)
    if got != exp:
        fails += 1
        print(f"Random case {case}: FAIL grid={grid} expected={exp} got={got}")
print(f"Brute-force random cases: 300 done")

# 4) Timing on 500x500
grid = [[random.randint(-1000, 1000) for _ in range(500)] for _ in range(500)]
t0 = time.perf_counter()
res = sol.maximumAmount(grid)
dt = time.perf_counter() - t0
print(f"500x500 grid: result={res}, runtime={dt:.3f}s")
if dt > 2.0:
    fails += 1
    print("TIME FAIL: exceeded 2s")

print("ALL PASS" if fails == 0 else f"{fails} FAILURES")