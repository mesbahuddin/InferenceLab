import random
import subprocess
import sys

def brute(s):
    # literally simulate: repeatedly replace the LEFTMOST "WA" with "AC"
    while True:
        i = s.find("WA")
        if i == -1:
            return s
        s = s[:i] + "AC" + s[i+2:]

def run_solution(s):
    p = subprocess.run([sys.executable, "solution.py"], input=s + "\n",
                       capture_output=True, text=True)
    return p.stdout.strip()

random.seed(12345)
fails = 0
tested = 0
for t in range(2500):
    alpha = random.choice(["WAC", "WA"])
    n = random.randint(1, 12)
    s = ''.join(random.choice(alpha) for _ in range(n))
    tested += 1
    exp = brute(s)
    got = run_solution(s)
    if exp != got:
        fails += 1
        print("MISMATCH", s, "expected", exp, "got", got)
        if fails > 5:
            break

print(f"tested {tested} random strings, mismatches: {fails}")
sys.exit(1 if fails else 0)