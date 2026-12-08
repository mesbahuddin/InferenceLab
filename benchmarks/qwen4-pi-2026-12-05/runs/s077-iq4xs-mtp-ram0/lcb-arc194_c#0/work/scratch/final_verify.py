import random, time, sys
sys.path.insert(0, '..')
from solution import solve
from core import solve_dijkstra, cost_for_toggle

# 1) Cross-check vs Dijkstra on small random cases (varied C ranges)
def rand_case(rng, Nmax, Cmax):
    N = rng.randint(1, Nmax)
    A = [rng.randint(0,1) for _ in range(N)]
    B = [rng.randint(0,1) for _ in range(N)]
    C = [rng.randint(1,Cmax) for _ in range(N)]
    return A,B,C

rng = random.Random(1234)
mism = 0
tests = 0
for _ in range(1200):
    A,B,C = rand_case(rng, 8, 15)
    a = solve_dijkstra(A,B,C)
    b = solve(A,B,C)
    tests += 1
    if a != b:
        mism += 1
        if mism <= 5:
            print("MISMATCH dij", a, b, A, B, C)
print("vs dijkstra:", mism, "/", tests)

# 2) Cross-check vs brute cost_for_toggle scan on medium N
def brute_scan(A,B,C):
    N=len(A)
    X=[i for i in range(N) if A[i]==1 and B[i]==0]
    Y=[i for i in range(N) if A[i]==0 and B[i]==1]
    S1=[i for i in range(N) if A[i]==1 and B[i]==1]
    order=sorted(S1,key=lambda i:-C[i])
    best=None
    for t in range(len(S1)+1):
        c=cost_for_toggle(X,Y,S1,order[:t],C,'largest_last')
        if best is None or c<best: best=c
    return best

rng = random.Random(5678)
mism2 = 0
for _ in range(200):
    A,B,C = rand_case(rng, 45, 100000)
    a = brute_scan(A,B,C)
    b = solve(A,B,C)
    if a != b:
        mism2 += 1
        if mism2 <= 5:
            print("MISMATCH scan", a, b, len(A))
print("vs brute_scan:", mism2, "/200")

# 3) Edge cases
print("A==B all1:", solve([1,1,1],[1,1,1],[5,5,5]), "(expect 0)")
print("A==B all0:", solve([0,0,0],[0,0,0],[5,5,5]), "(expect 0)")
print("N=1 X:", solve([1],[0],[7]), "(expect 7*? )")
print("N=1 Y:", solve([0],[1],[7]))
print("N=1 s1:", solve([1],[1],[7]), "(expect 0)")
print("maxC:", solve([1,0],[0,1],[10**6,10**6]))

# 4) Performance at N=2e5 (worst case: many s1)
rng = random.Random(1)
N = 200000
A = [1]*N
B = [1]*N  # all s1 -> s = N
C = [rng.randint(1,10**6) for _ in range(N)]
t0=time.time(); r=solve(A,B,C); t1=time.time()
print("N=2e5 all-s1:", r, "in", round(t1-t0,3),"s")

A = [rng.randint(0,1) for _ in range(N)]
B = [rng.randint(0,1) for _ in range(N)]
C = [rng.randint(1,10**6) for _ in range(N)]
t0=time.time(); r=solve(A,B,C); t1=time.time()
print("N=2e5 random:", r, "in", round(t1-t0,3),"s")