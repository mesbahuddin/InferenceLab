import sys, random, subprocess
sys.path.insert(0, '.')
from brute import solve_brute

random.seed(123)
bad = 0
tests = []
for _ in range(300):
    W = random.randint(0, 8); H = random.randint(0, 8)
    L = random.randint(0, W); R = random.randint(L, W)
    D = random.randint(0, H); U = random.randint(D, H)
    # ensure at least one block
    cells = sum(1 for x in range(W+1) for y in range(H+1)
                if not (L <= x <= R and D <= y <= U))
    if cells == 0:
        continue
    tests.append((W, H, L, R, D, U))

for (W, H, L, R, D, U) in tests:
    exp = solve_brute(W, H, L, R, D, U)
    inp = f"{W} {H} {L} {R} {D} {U}\n"
    got = int(subprocess.run([sys.executable, '../solution.py'], input=inp,
                             capture_output=True, text=True).stdout)
    if got != exp:
        bad += 1
        print("MISMATCH", W, H, L, R, D, U, "exp", exp, "got", got)
print("tested", len(tests), "mismatches:", bad)