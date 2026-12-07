import random
import subprocess
import sys

def gen(seed):
    rnd = random.Random(seed)
    n = rnd.randint(1, 12)
    vmax = rnd.randint(2, 15)
    q = rnd.randint(1, 20)
    lines = [str(n)]
    for _ in range(n):
        l = rnd.randint(1, vmax); r = rnd.randint(l, vmax)
        lines.append(f"{l} {r}")
    lines.append(str(q))
    for _ in range(q):
        lines.append(str(rnd.randint(1, vmax)))
    return '\n'.join(lines) + '\n'

fails = 0
trials = 500
for seed in range(trials):
    inp = gen(seed)
    a = subprocess.run([sys.executable, 'brute.py'], input=inp, capture_output=True).stdout
    b = subprocess.run([sys.executable, 'solution.py'], input=inp, capture_output=True).stdout
    if a.strip() != b.strip():
        fails += 1
        print("MISMATCH seed", seed)
        print(inp)
        print("brute:", a)
        print("sol  :", b)
        if fails > 3:
            break
print(f"done: {trials} trials, {fails} mismatches")