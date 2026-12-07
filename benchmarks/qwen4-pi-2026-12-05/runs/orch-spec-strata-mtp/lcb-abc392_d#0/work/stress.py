import random, subprocess, sys

random.seed(42)
for t in range(400):
    n = random.randint(2, 5)
    lines = [str(n)]
    for _ in range(n):
        k = random.randint(1, 8)
        faces = [random.randint(1, 6) for _ in range(k)]
        lines.append(" ".join(map(str, [k] + faces)))
    inp = "\n".join(lines) + "\n"
    r1 = subprocess.run([sys.executable, "solution.py"], input=inp, capture_output=True, text=True)
    r2 = subprocess.run([sys.executable, "brute.py"], input=inp, capture_output=True, text=True)
    a, b = float(r1.stdout), float(r2.stdout)
    if abs(a - b) > 1e-12:
        print("MISMATCH", inp, a, b)
        sys.exit(1)
print("All 400 random tests passed")