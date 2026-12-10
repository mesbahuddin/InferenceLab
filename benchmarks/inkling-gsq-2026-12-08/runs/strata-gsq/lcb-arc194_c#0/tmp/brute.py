import sys
from itertools import permutations

def load():
    data = sys.stdin.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1+n]))
    B = list(map(int, data[1+n:1+2*n]))
    C = list(map(int, data[1+2*n:1+3*n]))
    return n, A, B, C

def cost_for(order, A, B, C):
    cur = A[:]
    tot = 0
    for i in order:
        cur[i] ^= 1
        tot += sum(cur[k]*C[k] for k in range(len(cur)))
    assert cur == B
    return tot

n, A, B, C = load()
D = [i for i in range(n) if A[i] != B[i]]
best = None
for perm in permutations(D):
    c = cost_for(perm, A, B, C)
    if best is None or c < best:
        best = c
print("best:", best)
