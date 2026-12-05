import heapq, random, sys

def dijkstra(N, A, B, C):
    # state = bits of A (as int), cost = min total cost so far
    start = 0
    for i in range(N):
        if A[i]: start |= (1 << i)
    target = 0
    for i in range(N):
        if B[i]: target |= (1 << i)
    # initial weight
    init = sum(C[i] for i in range(N) if A[i])
    INF = float('inf')
    dist = {start: 0}
    pq = [(0, start)]
    while pq:
        d, s = heapq.heappop(pq)
        if d > dist.get(s, INF):
            continue
        if s == target:
            return d
        for i in range(N):
            # flip position i
            if s & (1 << i):
                ns = s & ~(1 << i)
                nw = 0
                # compute new weight: subtract C_i; need weight of s
                # compute weight quickly
                # weight(s) = sum C_j for bits j in s
                # but we don't store per-state weight; compute directly
                nw = 0
                tmp = ns
                while tmp:
                    lsb = tmp & (-tmp)
                    j = lsb.bit_length() - 1
                    nw += C[j]
                    tmp ^= lsb
                nd = d + nw
            else:
                ns = s | (1 << i)
                nw = 0
                tmp = ns
                while tmp:
                    lsb = tmp & (-tmp)
                    j = lsb.bit_length() - 1
                    nw += C[j]
                    tmp ^= lsb
                nd = d + nw
            if nd < dist.get(ns, INF):
                dist[ns] = nd
                heapq.heappush(pq, (nd, ns))
    return None

def greedy(N, A, B, C):
    P = []  # A_i=1, B_i=0
    Q = []  # A_i=0, B_i=1
    for i in range(N):
        if A[i] == 1 and B[i] == 0:
            P.append((C[i], i))
        elif A[i] == 0 and B[i] == 1:
            Q.append((C[i], i))
    P.sort(key=lambda x: -x[0])  # descending
    Q.sort(key=lambda x: x[0])   # ascending
    w = sum(C[i] for i in range(N) if A[i])
    total = 0
    for c, i in P:
        w -= c
        total += w
    for c, i in Q:
        w += c
        total += w
    return total

random.seed(123)
bad = 0
for trial in range(300):
    N = random.randint(1, 7)
    C = [random.randint(1, 12) for _ in range(N)]
    A = [random.randint(0, 1) for _ in range(N)]
    B = [random.randint(0, 1) for _ in range(N)]
    d = dijkstra(N, A, B, C)
    g = greedy(N, A, B, C)
    if d != g:
        bad += 1
        print("MISMATCH N=%d A=%s B=%s C=%s dijkstra=%s greedy=%s" % (N, A, B, C, d, g))
print("done, mismatches:", bad)

def strategy_all_down(N, A, B, C):
    X = [i for i in range(N) if A[i] == 1]
    bset = [i for i in range(N) if B[i] == 1]
    S0 = sum(C[i] for i in X)
    # phase 1: flip down all X, descending by C
    Xdesc = sorted(X, key=lambda i: -C[i])
    w = S0
    total = 0
    cum = 0
    for i in Xdesc:
        w -= C[i]
        total += w
    # phase 2: flip up all bset, ascending by C
    U = sorted(bset, key=lambda i: C[i])
    for i in U:
        w += C[i]
        total += w
    return total

bad2 = 0
for trial in range(300):
    N = random.randint(1, 7)
    C = [random.randint(1, 12) for _ in range(N)]
    A = [random.randint(0, 1) for _ in range(N)]
    B = [random.randint(0, 1) for _ in range(N)]
    d = dijkstra(N, A, B, C)
    s = strategy_all_down(N, A, B, C)
    if d != s:
        bad2 += 1
        if bad2 <= 5:
            print("MISMATCH all-down A=%s B=%s C=%s dijkstra=%s all-down=%s" % (A, B, C, d, s))
print("mismatches (all-down):", bad2)

from itertools import combinations

def best_two_phase(N, A, B, C):
    X = [i for i in range(N) if A[i] == 1]
    bset = [i for i in range(N) if B[i] == 1]
    S0 = sum(C[i] for i in X)
    X_n = [i for i in X if B[i] == 0]      # differing 1 -> 0
    X_b = [i for i in X if B[i] == 1]      # non-differing 1
    X_0 = [i for i in range(N) if A[i] == 0 and B[i] == 1]  # differing 0 -> 1
    best = None
    best_D = None
    # D_n = X_n fixed; D_b subset of X_b
    m_n = len(X_n)
    y = len(X_0)
    for r in range(len(X_b) + 1):
        for combo in combinations(X_b, r):
            D_b = list(combo)
            D = X_n + D_b
            m = len(D)
            # down order: descending by C
            Ddesc = sorted(D, key=lambda i: -C[i])
            w = S0
            down_cost = 0
            for i in Ddesc:
                w -= C[i]
                down_cost += w
            # up: U = D_b ∪ X_0, ascending by C
            U = sorted((D_b + X_0), key=lambda i: C[i])
            k = len(D_b)
            L = len(U)
            up_cost = 0
            for i in U:
                w += C[i]
                up_cost += w
            total = down_cost + up_cost
            if best is None or total < best:
                best = total
                best_D = D_b
    return best, best_D

bad3 = 0
for trial in range(300):
    N = random.randint(1, 7)
    C = [random.randint(1, 12) for _ in range(N)]
    A = [random.randint(0, 1) for _ in range(N)]
    B = [random.randint(0, 1) for _ in range(N)]
    d = dijkstra(N, A, B, C)
    s, _ = best_two_phase(N, A, B, C)
    if d != s:
        bad3 += 1
        if bad3 <= 6:
            print("MISMATCH 2-phase A=%s B=%s C=%s dijkstra=%s 2phase=%s" % (A, B, C, d, s))
print("mismatches (best 2-phase):", bad3)

def opt_D_b(N, A, B, C):
    X_n = [i for i in range(N) if A[i]==1 and B[i]==0]
    X_b = [i for i in range(N) if A[i]==1 and B[i]==1]
    X_0 = [i for i in range(N) if A[i]==0 and B[i]==1]
    S0 = sum(C[i] for i in range(N) if A[i]==1)
    best = None; best_D = None; best_k = None
    for r in range(len(X_b)+1):
        for combo in combinations(X_b, r):
            D_b = list(combo)
            D = X_n + D_b
            m = len(D)
            Ddesc = sorted(D, key=lambda i: -C[i])
            w = S0; down_cost = 0
            for i in Ddesc:
                w -= C[i]; down_cost += w
            U = sorted((D_b + X_0), key=lambda i: C[i])
            up_cost = 0
            for i in U:
                w += C[i]; up_cost += w
            total = down_cost + up_cost
            if best is None or total < best:
                best = total; best_D = D_b
    return best, best_D

def is_threshold(X_b, D_b, comp):
    # returns the set of C values required
    lev = set(C[i] for i in X_b)
    if not lev:
        return True
    target_C = set(C[i] for i in D_b)
    # sort unique C values
    uniq = sorted(lev)
    for t in uniq:
        if comp=='>=':
            thresh = {i for i in X_b if C[i] >= t}
        elif comp=='<=':
            thresh = {i for i in X_b if C[i] <= t}
        elif comp=='>':
            thresh = {i for i in X_b if C[i] > t}
        elif comp=='<':
            thresh = {i for i in X_b if C[i] < t}
        if set(thresh) == set(D_b):
            return True
    return False

bad_thresh = 0
tot = 0
for trial in range(200):
    N = random.randint(1, 8)
    C = [random.randint(1, 10) for _ in range(N)]
    A = [random.randint(0, 1) for _ in range(N)]
    B = [random.randint(0, 1) for _ in range(N)]
    if not any(A[i]==1 and B[i]==1 for i in range(N)):
        continue
    tot += 1
    _, D_b = opt_D_b(N, A, B, C)
    X_b = [i for i in range(N) if A[i]==1 and B[i]==1]
    # check threshold
    ok = any(is_threshold(X_b, D_b, comp) for comp in ['>=','<=','>','<'])
    if not ok:
        bad_thresh += 1
        print("NOT threshold A=%s B=%s C=%s D_b=%s" % (A, B, C, D_b))
print("non-threshold:", bad_thresh, "of", tot)

def direction(X_b, D_b):
    lev = sorted(set(C_dummy[i] for i in X_b))
    target_C = set(C_dummy[i] for i in D_b)
    # check >= threshold
    for t in sorted(set(C_dummy[i] for i in X_b)):
        if set(C_dummy[i] for i in X_b if C_dummy[i] >= t) == target_C: return '>='
    for t in sorted(set(C_dummy[i] for i in X_b)):
        if set(C_dummy[i] for i in X_b if C_dummy[i] <= t) == target_C: return '<='
    return '?'

import random as rnd
from itertools import combinations
bad = 0
for trial in range(200):
    N = rnd.randint(1, 8)
    C = [rnd.randint(1, 12) for _ in range(N)]
    C_dummy = C
    A = [rnd.randint(0,1) for _ in range(N)]
    B = [rnd.randint(0,1) for _ in range(N)]
    X_b = [i for i in range(N) if A[i]==1 and B[i]==1]
    if not X_b: continue
    _, D_b = opt_D_b(N, A, B, C)
    d1 = direction(X_b, D_b)
    if d1 == '?': print("?:", A, B, C, D_b); bad += 1
    elif d1 == '>=' and len(D_b) > 0 and len(D_b) < len(X_b):
        pass
print("bad dir:", bad)
# distribution
from collections import Counter
cnt = Counter()
for trial in range(200):
    N = rnd.randint(1, 8)
    C = [rnd.randint(1, 12) for _ in range(N)]
    C_dummy = C
    A = [rnd.randint(0,1) for _ in range(N)]
    B = [rnd.randint(0,1) for _ in range(N)]
    X_b = [i for i in range(N) if A[i]==1 and B[i]==1]
    if not X_b: continue
    _, D_b = opt_D_b(N, A, B, C)
    if not D_b:
        cnt['empty'] += 1
    elif len(D_b) == len(X_b):
        cnt['all'] += 1
    else:
        cnt[direction(X_b, D_b)] += 1
print(cnt)

bad_thresh2 = 0
tot2 = 0
for trial in range(300):
    N = rnd.randint(1, 8)
    C = [rnd.randint(1, 12) for _ in range(N)]
    C_dummy = C
    A = [rnd.randint(0,1) for _ in range(N)]
    B = [rnd.randint(0,1) for _ in range(N)]
    X_b = [i for i in range(N) if A[i]==1 and B[i]==1]
    if not X_b: continue
    tot2 += 1
    _, D_b = opt_D_b(N, A, B, C)
    Dset = set(D_b)
    ok = False
    levs = sorted(set(C[i] for i in X_b))
    # check >= threshold
    for t in [levs[0]-1] + [x+0.5 for x in levs] + [levs[-1]+1]:
        thresh = {i for i in X_b if C[i] >= t}
        if thresh == Dset: ok = True; break
    if not ok:
        bad_thresh2 += 1
        if bad_thresh2 <= 5:
            print("NOT >=-threshold A=%s B=%s C=%s D_b=%s" % (A, B, C, D_b))
print("not >= threshold:", bad_thresh2, "of", tot2)

def total_cost_closed(N, A, B, C, D_b):
    X_n = [i for i in range(N) if A[i]==1 and B[i]==0]           # differing 1s
    X_a = [i for i in range(N) if A[i]==1 and B[i]==1]           # non-diff 1s
    X_0 = [i for i in range(N) if A[i]==0 and B[i]==1]           # differing 0s
    X_00 = [i for i in range(N) if A[i]==0 and B[i]==0]          # non-diff 0s
    D = X_n + list(D_b)
    U = list(D_b) + X_0
    m = len(D); L = len(U)
    W = sum(C[i] for i in X_a if i not in set(D_b))               # weight after down phase
    # down cost: m*W + sum_{i in D} C_i*(r_i - 1), descending order (tiebreak by index)
    D_sorted = sorted(D, key=lambda i: (-C[i], i))
    r = {i: k+1 for k, i in enumerate(D_sorted)}
    down_cost = m * W + sum(C[i]*(r[i]-1) for i in D)
    # up cost: L*W + sum_{i in U} C_i*(L - r'_i + 1), ascending order (tiebreak by index)
    U_sorted = sorted(U, key=lambda i: (C[i], i))
    rp = {i: k+1 for k, i in enumerate(U_sorted)}
    up_cost = L * W + sum(C[i]*(L - rp[i] + 1) for i in U)
    return down_cost + up_cost

for trial in range(100):
    N = rnd.randint(1, 7)
    C = [rnd.randint(1, 12) for _ in range(N)]
    A = [rnd.randint(0,1) for _ in range(N)]
    B = [rnd.randint(0,1) for _ in range(N)]
    X_b = [i for i in range(N) if A[i]==1 and B[i]==1]
    for r in range(len(X_b)+1):
        for combo in combinations(X_b, r):
            D_b = list(combo)
            # simulation
            X = [i for i in range(N) if A[i]==1]
            S0 = sum(C[i] for i in X)
            D = [i for i in range(N) if A[i]==1 and (A[i]==1 and True)]
            # proper 2-phase simulation
            X_n = [i for i in range(N) if A[i]==1 and B[i]==0]
            X_big = list(D_b)
            D = X_n + X_big
            Ddesc = sorted(D, key=lambda i: (-C[i], i))
            w = S0; tot = 0
            for i in Ddesc:
                w -= C[i]; tot += w
            X_0 = [i for i in range(N) if A[i]==0 and B[i]==1]
            U = sorted((X_big + X_0), key=lambda i: (C[i], i))
            for i in U:
                w += C[i]; tot += w
            closed = total_cost_closed(N, A, B, C, D_b)
            assert closed == tot, (A, B, C, D_b, closed, tot)
print("identity OK")

def total_cost_candidate(N, A, B, C, k, pre):
    # pre: precomputed dict with sorted orders, counts, etc.
    # D_b = first k elements in descending order of X_b
    X_n = pre['X_n']; X_b = pre['X_b']; X_0 = pre['X_0']
    n = pre['n']; y = pre['y']
    c_sorted = pre['c_b_desc']  # descending C values of X_b
    c_k = c_sorted[k-1] if k >= 1 else None
    # For each X_n element: q_n, tie_n precomputed; q_b(C_i) via binary search
    import bisect
    total = 0
    # X_n part
    for i in X_n:
        a = C[i]
        q_b_a = bisect.bisect_left(pre['b_C_desc_unique_prefix'] if False else pre['b_C_Asc'], a, 0, len(pre['b_C_Asc']))  # placeholder
        total += 0
    return total
