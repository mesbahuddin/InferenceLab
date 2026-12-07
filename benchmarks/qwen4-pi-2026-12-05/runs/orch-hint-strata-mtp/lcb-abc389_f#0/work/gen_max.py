import random, time, subprocess, sys

random.seed(999)
N, Q, V = 200000, 300000, 500000
lines = [str(N)]
for _ in range(N):
    L = random.randint(1, V); R = random.randint(L, V)
    lines.append(f"{L} {R}")
lines.append(str(Q))
lines += [str(random.randint(1, V)) for _ in range(Q)]
inp = "\n".join(lines)

t0 = time.perf_counter()
out = subprocess.run([sys.executable, "solution.py"], input=inp,
                     capture_output=True, text=True).stdout
t1 = time.perf_counter()
print(f"max-size run: {t1 - t0:.2f}s, {len(out.splitlines())} answer lines")

# also brute-check a mid-size random test against simulation
def brute(data):
    it = iter(data.split())
    n = int(next(it)); cs = [(int(next(it)), int(next(it))) for _ in range(n)]
    q = int(next(it)); res = []
    for _ in range(q):
        r = int(next(it))
        for L, R in cs:
            if L <= r <= R: r += 1
        res.append(str(r))
    return "\n".join(res)

random.seed(7)
N2, Q2, V2 = 2000, 500, 5000
l2 = [str(N2)] + [f"{random.randint(1,V2)} {random.randint(1,V2)}" for _ in range(N2)]
l2 = [str(N2)]
cs = []
for _ in range(N2):
    L = random.randint(1, V2); R = random.randint(L, V2); cs.append((L, R))
    l2.append(f"{L} {R}")
l2.append(str(Q2))
qs = [random.randint(1, V2) for _ in range(Q2)]
l2 += map(str, qs)
inp2 = "\n".join(l2)
o2 = subprocess.run([sys.executable, "solution.py"], input=inp2, capture_output=True, text=True).stdout
print("mid-size cross-check:", "OK" if o2 == brute(inp2) else "FAIL")