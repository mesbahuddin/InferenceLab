import random, subprocess, sys

def run(script, inp):
    out = subprocess.run([sys.executable, script], input=inp.encode(), capture_output=True, timeout=30).stdout
    return tuple(out.split())

def gen(rnd, nmax, vmax, qmax, qmin=1):
    n = rnd.randint(1, nmax)
    lines = [str(n)]
    for _ in range(n):
        l = rnd.randint(1, vmax); r = rnd.randint(l, vmax)
        lines.append(f"{l} {r}")
    q = rnd.randint(qmin, qmax)
    lines.append(str(q))
    for _ in range(q):
        lines.append(str(rnd.randint(1, vmax)))
    return '\n'.join(lines) + '\n'

fails = 0
rnd = random.Random(12345)
# Phase 1: small tests
for t in range(300):
    inp = gen(rnd, 8, 15, 10)
    a, b = run('brute.py', inp), run('solution.py', inp)
    if a != b:
        fails += 1
        print("MISMATCH small seed", t); print(inp); print("brute:", a); print("sol:", b)
        if fails > 3: sys.exit(1)
print(f"phase1: 300 trials, {fails} mismatches")

# Phase 2: Q > 4096, small values -> multiple blocks
for t in range(20):
    q = rnd.randint(4097, 12000)
    inp = gen(rnd, 20, 10, q, qmin=4097)
    a, b = run('brute.py', inp), run('solution.py', inp)
    if a != b:
        fails += 1
        print("MISMATCH big-Q trial", t, "Q=", q)
        print(inp[:500]); print("brute:", a[:200]); print("sol:", b[:200])
        if fails > 3: sys.exit(1)
print(f"phase2: 20 trials (Q>4096), total mismatches: {fails}")