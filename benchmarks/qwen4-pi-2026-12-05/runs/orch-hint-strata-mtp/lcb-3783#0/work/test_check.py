import json, time, itertools, sys
from solution import Solution

s = Solution()

# 1) samples
with open('samples/samples.json') as f:
    samples = json.load(f)
ok = True
for i, t in enumerate(samples):
    args = [json.loads(line) for line in t['input'].split()]
    got = s.permute(*args)
    exp = json.loads(t['output'])
    status = 'PASS' if got == exp else 'FAIL'
    if got != exp: ok = False
    print(f"sample {i}: {args} -> {got} expected {exp} {status}")
print("samples:", "ALL PASS" if ok else "FAILURES")

# 2) brute force for n <= 8
def brute(n):
    return [list(p) for p in itertools.permutations(range(1, n+1))
            if all((p[i] % 2) != (p[i+1] % 2) for i in range(n-1))]

bf_ok = True
tested = 0
for n in range(1, 9):
    perms = brute(n)
    for k in range(1, len(perms) + 3):
        got = s.permute(n, k)
        exp = perms[k-1] if k <= len(perms) else []
        tested += 1
        if got != exp:
            bf_ok = False
            print(f"BRUTE FAIL n={n} k={k}: got {got}, exp {exp}")
print(f"brute force (n<=8, k up to count+2): {tested} cases:", "ALL PASS" if bf_ok else "FAILURES")

# 3) timing
for n, k in [(100, 10**15), (99, 1)]:
    t0 = time.perf_counter()
    r = s.permute(n, k)
    dt = time.perf_counter() - t0
    valid = all((r[i] % 2) != (r[i+1] % 2) for i in range(n-1)) and sorted(r) == list(range(1, n+1))
    print(f"n={n}, k={k}: {dt*1000:.3f} ms, valid alternating perm: {valid}, first 10: {r[:10]}")