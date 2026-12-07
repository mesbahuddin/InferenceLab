import random, subprocess, sys

def gen(rng):
    N = rng.randint(1, 12)
    W = rng.randint(1, N)
    cells = rng.sample([(x, y) for x in range(1, W + 1) for y in range(1, 16)], N)
    lines = [f"{N} {W}"]
    for (x, y) in cells:
        lines.append(f"{x} {y}")
    Q = rng.randint(1, 15)
    lines.append(str(Q))
    for _ in range(Q):
        T = rng.randint(1, 25)
        A = rng.randint(1, N)
        lines.append(f"{T} {A}")
    return "\n".join(lines) + "\n"

def run(script, inp):
    p = subprocess.run([sys.executable, script], input=inp.encode(),
                       stdout=subprocess.PIPE)
    return p.stdout.decode()

rng = random.Random(12345)
bad = 0
TRIALS = 500
for trial in range(TRIALS):
    inp = gen(rng)
    a = run("solution.py", inp)
    b = run("brute.py", inp)
    if a != b:
        bad += 1
        print("MISMATCH on trial", trial)
        print(inp)
        print("solution:", repr(a))
        print("brute   :", repr(b))
        if bad >= 3:
            break
print(f"done: {TRIALS - bad}/{TRIALS} passed" if bad == 0 else f"{bad} mismatches")