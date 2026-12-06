import random, itertools, heapq
from brute import brute

def all_structures(n, A, B, C):
    """Enumerate: each diff index flipped exactly once; each common-one index flipped 0 or 2 times (off then on);
    all offs before all ons. Try all merge orders of offs/ons to find best for this family."""
    D1 = [i for i in range(n) if A[i] == 1 and B[i] == 0]  # must off
    D0 = [i for i in range(n) if A[i] == 0 and B[i] == 1]  # must on
    K1 = [i for i in range(n) if A[i] == 1 and B[i] == 1]  # common ones (excursion candidates)
    best = None
    bestS = None
    # choose subset S of K1 for excursion -> 2^|K1| (small only)
    for mask in range(1 << len(K1)):
        S = [K1[j] for j in range(len(K1)) if mask >> j & 1]
        offs = [(C[i], i, 'off') for i in D1] + [(C[i], i, 'offx') for i in S]
        ons = [(C[i], i, 'on') for i in D0] + [(C[i], i, 'onx') for i in S]
        # try all interleavings? too many. Instead try: all offs then all ons, various internal orders
        # brute over permutations of offs and ons separately (small n)
        for off_perm in itertools.permutations(offs):
            for on_perm in itertools.permutations(ons):
                cur = list(A)
                total = 0
                for _, i, kind in off_perm + on_perm:
                    cur[i] ^= 1
                    total += sum(cur[k] * C[k] for k in range(n))
                if best is None or total < best:
                    best = total
                    bestS = S
    return best, bestS

random.seed(42)
for trial in range(200):
    n = random.randint(1, 7)
    A = [random.randint(0, 1) for _ in range(n)]
    B = [random.randint(0, 1) for _ in range(n)]
    C = [random.randint(1, 12) for _ in range(n)]
    b = brute(n, A, B, C)
    f, S = all_structures(n, A, B, C)
    status = "OK" if b == f else "MISMATCH"
    if status == "MISMATCH":
        print(status, n, A, B, C, "brute:", b, "family:", f)
print("done")