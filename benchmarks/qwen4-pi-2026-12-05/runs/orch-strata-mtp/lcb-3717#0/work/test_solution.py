import json
import random
import time
from typing import List

from solution import Solution


def brute(nums: List[int], x: int, k: int) -> int:
    n = len(nums)
    m = n - x + 1
    cost = []
    for i in range(m):
        s = sorted(nums[i:i + x])
        med = s[x // 2]
        cost.append(sum(abs(v - med) for v in s))
    BIG = 10 ** 18
    prev = [0] * (n + 1)
    for _ in range(k):
        cur = [BIG] * (n + 1)
        best = BIG
        for i in range(1, n + 1):
            if i >= x:
                p = prev[i - x]
                if p < BIG:
                    c = p + cost[i - x]
                    if c < best:
                        best = c
            cur[i] = best
        prev = cur
    return prev[n]


def test_samples():
    with open("samples/samples.json") as f:
        tests = json.load(f)
    sol = Solution()
    for idx, t in enumerate(tests):
        lines = t["input"].strip().split("\n")
        nums = json.loads(lines[0])
        x = json.loads(lines[1])
        k = json.loads(lines[2])
        expected = json.loads(t["output"])
        got = sol.minOperations(nums, x, k)
        status = "PASS" if got == expected else "FAIL"
        print(f"Sample {idx + 1}: {status}  got={got} expected={expected}")
        assert got == expected, f"Sample {idx + 1} failed"


def test_random():
    rng = random.Random(12345)
    sol = Solution()
    cases = 0
    while cases < 300:
        n = rng.randint(2, 30)
        x = rng.randint(2, n)
        kmax = n // x
        if kmax < 1:
            continue
        k = rng.randint(1, kmax)
        nums = [rng.randint(-20, 20) for _ in range(n)]
        got = sol.minOperations(nums, x, k)
        exp = brute(nums, x, k)
        assert got == exp, f"Mismatch nums={nums} x={x} k={k}: got={got} exp={exp}"
        cases += 1
    print(f"Random tests: PASS ({cases} cases vs brute force)")


def test_timing():
    rng = random.Random(999)
    sol = Solution()
    n = 100000
    for x, k in [(6666, 15), (2, 15), (1000, 15)]:
        nums = [rng.randint(-10 ** 6, 10 ** 6) for _ in range(n)]
        t0 = time.perf_counter()
        res = sol.minOperations(nums, x, k)
        dt = time.perf_counter() - t0
        print(f"Timing n={n}, x={x}, k={k}: {dt:.3f}s  result={res}  "
              f"{'OK' if dt < 3.0 else 'TOO SLOW'}")
        assert dt < 3.0, f"Too slow for x={x}, k={k}"


if __name__ == "__main__":
    test_samples()
    test_random()
    test_timing()
    print("All tests passed.")