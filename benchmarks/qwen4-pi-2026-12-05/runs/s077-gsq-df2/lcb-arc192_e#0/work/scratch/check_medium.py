import sys, random, subprocess
sys.path.insert(0, '.')
from brute import solve_brute
MOD = 998244353

random.seed(99)
bad = 0; n = 0
for _ in range(120):
    W = random.randint(20, 80); H = random.randint(20, 80)
    L = random.randint(0, W); R = random.randint(L, W)
    D = random.randint(0, H); U = random.randint(D, H)
    cells = sum(1 for x in range(W+1) for y in range(H+1)
                if not (L <= x <= R and D <= y <= U))
    if cells == 0: continue
    exp = solve_brute(W, H, L, R, D, U) % MOD
    got = int(subprocess.run([sys.executable, '../solution.py'],
                 input=f"{W} {H} {L} {R} {D} {U}\n",
                 capture_output=True, text=True).stdout)
    n += 1
    if got != exp:
        bad += 1
        print("MISMATCH", W, H, L, R, D, U, exp, got)
print("tested", n, "mismatches:", bad)
# a few degenerate / edge shapes
edges = [(0,0,0,0,0,0),(1,0,0,1,0,0),(0,1,0,0,0,1),(5,5,0,5,0,5),(5,5,5,5,5,5),
         (1,1,0,1,0,1),(2,2,1,1,0,0),(3,3,0,0,0,0),(3,3,3,3,3,3),(3,3,1,2,1,2),
         (7,1,0,7,0,1),(1,7,0,1,0,7),(4,4,2,2,2,2),(4,4,0,2,0,2)]
for (W,H,L,R,D,U) in edges:
    cells = sum(1 for x in range(W+1) for y in range(H+1)
                if not (L <= x <= R and D <= y <= U))
    if cells == 0: continue
    exp = solve_brute(W,H,L,R,D,U) % MOD
    got = int(subprocess.run([sys.executable, '../solution.py'],
                input=f"{W} {H} {L} {R} {D} {U}\n", capture_output=True, text=True).stdout)
    print((W,H,L,R,D,U), "exp", exp, "got", got, "OK" if exp==got else "BAD")