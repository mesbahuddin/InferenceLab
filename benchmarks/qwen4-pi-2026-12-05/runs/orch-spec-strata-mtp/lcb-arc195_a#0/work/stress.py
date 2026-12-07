import random, subprocess, sys

def run(script, inp):
    return subprocess.run([sys.executable, script], input=inp,
                          capture_output=True, text=True).stdout.strip()

random.seed(12345)
mismatches = 0
TRIALS = 500
for t in range(TRIALS):
    N = random.randint(1, 8)
    M = random.randint(1, N)
    A = [random.randint(1, 3) for _ in range(N)]
    B = [random.randint(1, 3) for _ in range(M)]
    inp = f"{N} {M}\n{' '.join(map(str, A))}\n{' '.join(map(str, B))}\n"
    r1 = run("solution.py", inp)
    r2 = run("brute.py", inp)
    if r1 != r2:
        mismatches += 1
        print("MISMATCH on case:")
        print(inp)
        print("solution:", r1, " brute:", r2)
        if mismatches >= 5:
            break

print(f"Done: {TRIALS} cases, {mismatches} mismatches")