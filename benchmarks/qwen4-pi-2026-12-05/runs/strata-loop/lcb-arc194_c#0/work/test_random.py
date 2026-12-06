import random, subprocess, sys
sys.path.insert(0, '.')
from brute import brute

def solve_formula(n, A, B, C):
    total = 0
    o1 = []
    o0 = []
    d = 0
    wK = 0
    for i in range(n):
        if A[i] == B[i]:
            if A[i] == 1:
                wK += C[i]
        else:
            d += 1
            if A[i] == 1:
                o1.append(C[i])
            else:
                o0.append(C[i])
    total += wK * d
    o1.sort(reverse=True)
    for m, c in enumerate(o1, 1):
        total += c * (m - 1)
    o0.sort()
    q = len(o0)
    for j, c in enumerate(o0, 1):
        total += c * (q - j + 1)
    return total

random.seed(1)
for trial in range(3000):
    n = random.randint(1, 8)
    A = [random.randint(0, 1) for _ in range(n)]
    B = [random.randint(0, 1) for _ in range(n)]
    C = [random.randint(1, 10) for _ in range(n)]
    b = brute(n, A, B, C)
    f = solve_formula(n, A, B, C)
    if b != f:
        print("MISMATCH", n, A, B, C, "brute:", b, "formula:", f)
        break
else:
    print("all ok")