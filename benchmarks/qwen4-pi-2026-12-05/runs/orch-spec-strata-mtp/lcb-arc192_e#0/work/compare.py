import random, subprocess, sys, itertools
sys.path.insert(0, '.')
import brute

def run_solution(inp):
    r = subprocess.run([sys.executable, 'solution.py'], input=inp.encode(),
                       capture_output=True, timeout=10)
    return r.stdout.decode().strip()

random.seed(42)
cases = []
# random small cases
while len(cases) < 300:
    W = random.randint(0, 7); H = random.randint(0, 7)
    L = random.randint(0, W); R = random.randint(L, W)
    D = random.randint(0, H); U = random.randint(D, H)
    if not (L <= R and D <= U):
        continue
    # ensure at least one block
    if L == 0 and R == W and D == 0 and U == H:
        continue
    cases.append((W, H, L, R, D, U))
# explicit edge cases: hole touching each border, hole covering all but one row/col
edge = [
    (7,7,0,7,0,6),(7,7,0,7,1,7),(7,7,0,6,0,7),(7,7,1,7,0,7),
    (7,7,0,6,0,6),(7,7,1,7,1,7),(0,0,0,0,0,0),
    (1,1,0,1,0,0),(1,1,0,0,0,1),(1,1,0,1,0,1),
    (2,2,0,2,0,1),(2,2,0,1,0,2),(7,0,0,7,0,0),(0,7,0,0,0,7),
    (5,5,2,2,3,3),(5,5,0,5,0,5),(6,6,0,5,0,5),(6,6,1,5,1,5),
]
for e in edge:
    W,H,L,R,D,U = e
    if L <= R and D <= U and not (L==0 and R==W and D==0 and U==H):
        cases.append(tuple(e))

mismatches = 0
for c in cases[:len(cases)]:
    W,H,L,R,D,U = c
    exp = str(brute.solve(W,H,L,R,D,U))
    got = run_solution(f"{W} {H} {L} {R} {D} {U}")
    if exp != got:
        mismatches += 1
        print("MISMATCH", c, "expected", exp, "got", got)
print(f"ran {len(cases)} cases, mismatches: {mismatches}")