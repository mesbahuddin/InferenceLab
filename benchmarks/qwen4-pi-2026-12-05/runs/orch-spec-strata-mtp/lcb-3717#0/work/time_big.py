import random, time
from solution import Solution

s = Solution()
random.seed(7)
cases = [
    (100000, 2, 1, "x=2, k=1"),
    (100000, 100, 1, "x=100, k=1"),
    (100000, 50000, 1, "x=50000, k=1"),
    (100000, 100000, 1, "x=1e5, k=1"),
    (100000, 15, 15, "x=15, k=15"),
    (100000, 6666, 15, "x=6666, k=15"),
]
# ensure k*x <= n for validity (all satisfy it here)
for n, x, k, label in cases:
    assert k * x <= n, (label, k*x, n)
    nums = [random.randint(-10**6, 10**6) for _ in range(n)]
    t0 = time.perf_counter()
    r = s.minOperations(nums, x, k)
    dt = time.perf_counter() - t0
    print(f"{label}: {dt:.3f}s -> {r}")
# worst-ish case: many windows evaluated with max k
nums = [random.randint(-10**6, 10**6) for _ in range(100000)]
t0 = time.perf_counter(); r = s.minOperations(nums, 2, 15); print(f"x=2, k=15: {time.perf_counter()-t0:.3f}s -> {r}")