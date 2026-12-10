import sys
from itertools import product

def solve(N, A, B, C):
    D = [i for i in range(N) if A[i] != B[i]]
    # try sequences: each D index flipped odd times, each non-D even times; cap flips
    best = None
    M = len(D)
    # enumerate orders: each index in D flipped exactly once, all permutations
    from itertools import permutations
    for perm in permutations(D):
        cur = list(A)
        total = 0
        for i in perm:
            cur[i] ^= 1
            total += sum(cur[k]*C[k] for k in range(N))
        if best is None or total < best:
            best = total
    # also try one extra flip of D indices (odd count => 3 flips) with small bounds
    # simple randomized check not needed; compare with formula
    return best

def formula(N, A, B, C):
    D1 = []
    D0 = []
    non_D = 0
    for i in range(N):
        if A[i] != B[i]:
            if A[i] == 1: D1.append(C[i])
            else: D0.append(C[i])
        else:
            if A[i] == 1: non_D += C[i]
    M = len(D1)+len(D0)
    m = len(D1)
    D1.sort(key=lambda x: -x)
    D0.sort(key=lambda x: x)
    total = non_D * M
    c = 0
    for j, cc in enumerate(D1):
        total += cc * j
    for j, cc in enumerate(D0):
        actual_pos = m + j + 1
        total += cc * (M - actual_pos + 1)
    return total

N, A, B, C = 20, None, None, None
# load sample 3
data = open('samples/3.in').read().split()
idx=0
N=int(data[idx]); idx+=1
A=[int(x) for x in data[idx:idx+N]]; idx+=N
B=[int(x) for x in data[idx:idx+N]]; idx+=N
C=[int(x) for x in data[idx:idx+N]]
print("brute (once per D):", solve(N,A,B,C))
print("formula:", formula(N,A,B,C))
print("expected:", open('samples/3.out').read().strip())
