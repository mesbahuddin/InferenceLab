import random
import subprocess
import sys

def brute_count(A, B):
    # count subsequences of A equal to B, exactly
    m = len(B)
    dp = [0] * (m + 1)
    dp[0] = 1
    for x in A:
        for j in range(m, 0, -1):
            if B[j - 1] == x:
                dp[j] += dp[j - 1]
    return dp[m]

def run_solution(A, B):
    n, m = len(A), len(B)
    inp = f"{n} {m}\n{' '.join(map(str, A))}\n{' '.join(map(str, B))}\n"
    p = subprocess.run([sys.executable, "solution.py"], input=inp.encode(),
                       capture_output=True)
    return p.stdout.decode().strip()

random.seed(42)
fails = 0
for t in range(500):
    n = random.randint(1, 8)
    m = random.randint(1, n)
    A = [random.randint(1, 3) for _ in range(n)]
    B = [random.randint(1, 3) for _ in range(m)]
    cnt = brute_count(A, B)
    expected = "Yes" if cnt >= 2 else "No"
    got = run_solution(A, B)
    if got != expected:
        fails += 1
        print("MISMATCH:", A, B, "count =", cnt, "expected", expected, "got", got)
        if fails > 5:
            break

print("done, failures:", fails)