import random
from itertools import combinations
from incr import solve, sim_total

def min_over_all_subsets(n, A, B, C):
    ones = [i for i in range(n) if A[i]==1 and B[i]==1]
    best = None
    for r in range(len(ones)+1):
        for S in combinations(ones, r):
            t = sim_total(n, A, B, C, set(S))
            if best is None or t < best:
                best = t
    return best

random.seed(31)
mm = 0
mm_pref = 0
for trial in range(400):
    n = random.randint(1, 10)
    A = [random.randint(0, 1) for _ in range(n)]
    B = [random.randint(0, 1) for _ in range(n)]
    C = [random.randint(1, 4) for _ in range(n)]
    f = solve(n, A, B, C)
    allsub = min_over_all_subsets(n, A, B, C)
    if f != allsub:
        mm += 1
        if mm <= 8:
            print("PREFIX!=ALLSUB", n, A, B, C, "solve:", f, "allsub:", allsub)
print("solve vs all-subsets mismatches:", mm, "/ 400")