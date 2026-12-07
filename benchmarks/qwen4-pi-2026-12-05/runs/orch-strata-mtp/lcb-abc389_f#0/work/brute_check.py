import sys, random, subprocess

def brute(N, contests, queries):
    out = []
    for X in queries:
        r = X
        for L, R in contests:
            if L <= r <= R:
                r += 1
        out.append(r)
    return out

random.seed(12345)
fails = 0
for t in range(300):
    N = random.randint(1, 8)
    Q = random.randint(1, 8)
    M = 20
    contests = []
    for _ in range(N):
        L = random.randint(1, M)
        R = random.randint(L, M)
        contests.append((L, R))
    queries = [random.randint(1, M) for _ in range(Q)]

    lines = [str(N)]
    for L, R in contests:
        lines.append(f"{L} {R}")
    lines.append(str(Q))
    for x in queries:
        lines.append(str(x))
    inp = "\n".join(lines) + "\n"

    got = subprocess.run([sys.executable, "solution.py"], input=inp,
                         capture_output=True, text=True).stdout.split()
    exp = brute(N, contests, queries)
    if list(map(int, got)) != exp:
        fails += 1
        print("FAIL case", t)
        print(inp)
        print("got", got, "exp", exp)
        if fails > 3:
            break

print("done, fails =", fails)