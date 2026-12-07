import random
import time
from solution import Solution


def timeit(name, nums, x, k):
    s = Solution()
    t0 = time.perf_counter()
    res = s.minOperations(nums, x, k)
    dt = time.perf_counter() - t0
    print(f"{name}: n={len(nums)} x={x} k={k} -> result={res} in {dt:.2f}s")


random.seed(7)
n = 100000
nums = [random.randint(-10**6, 10**6) for _ in range(n)]
timeit("random large", nums, 50, 15)
timeit("x=2", nums, 2, 15)
timeit("x=6666", nums, 6666, 15)
# extra stress: x=3 (max number of windows)
timeit("x=3", nums, 3, 15)