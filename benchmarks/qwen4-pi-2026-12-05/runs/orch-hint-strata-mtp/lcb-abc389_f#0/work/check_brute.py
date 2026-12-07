import random, subprocess, sys

def brute(data):
    it = iter(data.split())
    N = int(next(it)); contests = []
    for _ in range(N):
        contests.append((int(next(it)), int(next(it))))
    Q = int(next(it)); res = []
    for _ in range(Q):
        x = int(next(it)); r = x
        for L, R in contests:
            if L <= r <= R:
                r += 1
        res.append(str(r))
    return "\n".join(res)

random.seed(12345)
fails = 0
for t in range(300):
    N = random.randint(1, 30)
    V = random.choice([5, 20, 100])
    Q = random.randint(1, 30)
    lines = [str(N)]
    for _ in range(N):
        L = random.randint(1, V); R = L + random.randint(0, V - L)
        lines.append(f"{L} {R}")
    lines.append(str(Q))
    qs = [random.randint(1, V) for _ in range(Q)]
    lines += map(str, qs)
    inp = "\n".join(lines)
    out = subprocess.run([sys.executable, "solution.py"], input=inp,
                         capture_output=True, text=True).stdout
    exp = brute(inp)
    if out != exp:
        fails += 1
        print("FAIL on test", t)
        print(inp); print("got:", out); print("exp:", exp)
        break
print("brute-force cross-check:", "ALL 300 PASS" if fails == 0 else f"{fails} FAILURES")