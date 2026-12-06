import random
from brute import brute

def family_cost(n, A, B, C, S):
    offs = sorted([(C[i], i) for i in range(n) if (A[i]==1 and B[i]==0) or i in S], reverse=True)
    ons = sorted([(C[i], i) for i in range(n) if (A[i]==0 and B[i]==1) or i in S])
    cur = list(A)
    total = 0
    for _, i in offs + ons:
        cur[i] ^= 1
        total += sum(cur[k]*C[k] for k in range(n))
    return total

def best_family(n, A, B, C):
    K1 = [i for i in range(n) if A[i]==1 and B[i]==1]
    best = None; bestS = None
    for mask in range(1 << len(K1)):
        S = {K1[j] for j in range(len(K1)) if mask >> j & 1}
        c = family_cost(n, A, B, C, S)
        if best is None or c < best:
            best = c; bestS = S
    return best, bestS

random.seed(999)
mm = 0; thv = 0
for trial in range(400):
    n = random.randint(1, 10)
    A = [random.randint(0, 1) for _ in range(n)]
    B = [random.randint(0, 1) for _ in range(n)]
    # skewed C distributions
    mode = trial % 4
    if mode == 0: C = [random.randint(1, 10**6) for _ in range(n)]
    elif mode == 1: C = [random.choice([1, 2, 10**6]) for _ in range(n)]
    elif mode == 2: C = [10**6 if random.random() < 0.2 else random.randint(1, 5) for _ in range(n)]
    else: C = [random.randint(1, 100) for _ in range(n)]
    b = brute(n, A, B, C)
    f, S = best_family(n, A, B, C)
    if b != f:
        mm += 1
        print("FAMILY MISMATCH", n, A, B, C, b, f)
    # best over threshold sets only (S = {common ones with C >= t}) for distinct t
    distinct = sorted({C[i] for i in range(n) if A[i]==1 and B[i]==1}, reverse=True)
    bt = None
    for t in distinct + [10**18]:
        Sset = {i for i in range(n) if A[i]==1 and B[i]==1 and C[i] >= t}
        c = family_cost(n, A, B, C, Sset)
        if bt is None or c < bt: bt = c
    if bt != f:
        thv += 1
        print("THRESH-COST MISMATCH", n, A, B, C, "family:", f, "threshold:", bt)
print("family mismatches:", mm, " threshold violations:", thv, "/ 400")