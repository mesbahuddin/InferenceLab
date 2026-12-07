import random, subprocess, sys, time

random.seed(1)

# Case 1: 100 dice, ~1000 faces each, many distinct values
lines = ["100"]
for _ in range(100):
    faces = random.sample(range(1, 100001), 1000)
    lines.append(" ".join(map(str, [1000] + faces)))
open("worst1.in", "w").write("\n".join(lines) + "\n")

# Case 2: one die with 99000 faces, others small
lines = ["100"]
big = random.sample(range(1, 100001), 99000)
lines.append(" ".join(map(str, [99000] + big)))
for _ in range(99):
    k = random.randint(1, 100)
    faces = [random.randint(1, 100000) for _ in range(k)]
    lines.append(" ".join(map(str, [k] + faces)))
open("worst2.in", "w").write("\n".join(lines) + "\n")

for f in ("worst1.in", "worst2.in"):
    t0 = time.perf_counter()
    r = subprocess.run([sys.executable, "solution.py"], stdin=open(f), capture_output=True, text=True)
    t1 = time.perf_counter()
    print(f, "->", r.stdout.strip(), "time: %.3f s" % (t1 - t0))