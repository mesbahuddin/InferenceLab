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

random.seed(123)
violations = 0
for trial in range(300):
    n = random.randint(6, 11)
    A = [random.randint(0, 1) for _ in range(n)]
    B = [random.randint(0, 1) for _ in range(n)]
    C = [random.randint(1, 20) for _ in range(n)]
    b = brute(n, A, B, C)
    f, S = best_family(n, A, B, C)
    if b != f:
        print("FAMILY MISMATCH", n, A, B, C, b, f)
        continue
    # check threshold structure: exists t such that S = {common ones with C >= t}?
    K1 = [(C[i], i in S) for i in range(n) if A[i]==1 and B[i]==1]
    inc = sorted([c for c, s in K1 if s])
    exc = sorted([c for c, s in K1 if not s])
    # threshold: all included >= min included, all excluded <= max excluded; overlap = violation
    if inc and exc and min(inc) <= max(exc):
        violations += 1
        if violations <= 8:
            print("THRESHOLD VIOLATION", n, A, B, C, "S costs inc:", inc, "exc:", exc)
print("threshold violations:", violations, "/ 300")