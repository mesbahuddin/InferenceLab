import json, random, time, sys
from solution import Solution

sol = Solution()

# 1) samples
tests = json.load(open("samples/samples.json", encoding="utf-8"))
npass = 0
for idx, t in enumerate(tests):
    args = [json.loads(line) for line in t["input"].strip().splitlines()]
    got = sol.maximumAmount(*args)
    exp = json.loads(t["output"])
    ok = got == exp
    npass += ok
    print(f"sample {idx}: {'PASS' if ok else 'FAIL'} (got {got}, expected {exp})")
print(f"samples: {npass}/{len(tests)} passed")

# 2) timing on random 500x500
random.seed(42)
grid = [[random.randint(-1000, 1000) for _ in range(500)] for _ in range(500)]
t0 = time.perf_counter()
res = sol.maximumAmount(grid)
t1 = time.perf_counter()
print(f"500x500 random grid: result={res}, time={t1 - t0:.3f}s")