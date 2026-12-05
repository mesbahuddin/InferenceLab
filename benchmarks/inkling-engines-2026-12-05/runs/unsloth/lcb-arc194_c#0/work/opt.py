import bisect
import random

def build(N, A, B, C):
    X_n = []  # differing 1s (A=1,B=0)
    X_b = []  # non-differing 1s (A=1,B=1)
    X_0 = []  # differing 0s (A=0,B=1)
    for i in range(N):
        if A[i] == 1 and B[i] == 0:
            X_n.append(i)
        elif A[i] == 1 and B[i] == 1:
            X_b.append(i)
        elif A[i] == 0 and B[i] == 1:
            X_0.append(i)
    n = len(X_n); x = len(X_b); y = len(X_0)
    X_b.sort(key=lambda i: (-C[i], i))
    cb = [C[i] for i in X_b]
    total_Cb = sum(cb)
    # sorted ascending lists for binary search
    b_C_asc = sorted(cb)
    n_C_asc = sorted(C[i] for i in X_n)
    z_C_asc = sorted(C[i] for i in X_0)
    # groups by C for ties: X_n and X_b and X_0
    n_by_c = {}
    for i in X_n:
        n_by_c.setdefault(C[i], []).append(i)
    b_by_c = {}
    for i in X_b:
        b_by_c.setdefault(C[i], []).append(i)
    z_by_c = {}
    for i in X_0:
        z_by_c.setdefault(C[i], []).append(i)
    for v in n_by_c.values(): v.sort()
    for v in b_by_c.values(): v.sort()
    for v in z_by_c.values(): v.sort()

    def qn_query(a):
        # # X_n with C > a
        return n - bisect.bisect_right(n_C_asc, a)

    def qb_query(a):
        return x - bisect.bisect_right(b_C_asc, a)

    def cntge_query(a):
        return x - bisect.bisect_left(b_C_asc, a)

    def p0_query(a):
        return bisect.bisect_left(z_C_asc, a)

    def tie_n_query(i, a):
        v = n_by_c.get(a)
        if not v: return 0
        return bisect.bisect_left(v, i)

    def tie_b_query(a, i):
        v = b_by_c.get(a)
        if not v: return 0
        return bisect.bisect_left(v, i)

    def tie_0_query(a, i):
        v = z_by_c.get(a)
        if not v: return 0
        return bisect.bisect_left(v, i)

    # X_n data
    n_data = []
    for i in X_n:
        a = C[i]
        n_data.append((a, qn_query(a), qb_query(a), tie_n_query(i, a), tie_b_query(a, i)))
    # X_b data
    b_data = []
    for j in range(x):
        i = X_b[j]
        c = cb[j]
        p0 = p0_query(c)
        cntge = cntge_query(c)
        # ties
        tnb = tie_n_query(i, c)
        tie_b = tie_b_query(c, i)
        t0 = tie_0_query(c, i)
        b_data.append((c, qn_query(c), qb_query(c), p0, cntge, tnb, tie_b, t0))
    # X_0 data
    z_data = []
    for i in X_0:
        a = C[i]
        p0 = p0_query(a)
        qb = qb_query(a)
        cntge = cntge_query(a)
        tie0 = tie_0_query(a, i)
        tieb = tie_b_query(a, i)
        z_data.append((a, p0, qb, cntge, tie0, tieb))

    # prefix sums over X_b (j = 1..x)
    prefix_Cb = [0]*(x+1)
    prefix_TermB = [0]*(x+1)
    for j in range(x):
        c, qn, qb, p0, cntge, tnb, tie_b, t0 = b_data[j]
        prefix_Cb[j+1] = prefix_Cb[j] + c
        prefix_TermB[j+1] = prefix_TermB[j] + c * (qn + qb - p0 + cntge + tnb - t0 + y)

    # X_n sorted by qb ascending
    items_n = sorted(range(n), key=lambda idx: n_data[idx][2])
    pref_A0 = [0]*(n+1); pref_Cn = [0]*(n+1); pref_A1 = [0]*(n+1)
    qb_vals_n = [0]*n
    for k in range(n):
        idx = items_n[k]
        a, qn, qb, tn, tb = n_data[idx]
        A0 = a*(qn + tn)
        A1 = a*(qn + qb + tn + tb)
        pref_A0[k+1] = pref_A0[k] + A0
        pref_Cn[k+1] = pref_Cn[k] + a
        pref_A1[k+1] = pref_A1[k] + A1
        qb_vals_n[k] = qb
    total_A0 = pref_A0[n]; total_Cn = pref_Cn[n]; total_A1 = pref_A1[n]

    # X_0 sorted by qb ascending
    items_z = sorted(range(y), key=lambda idx: z_data[idx][2])
    pref_s0 = [0]*(y+1); pref_Cz = [0]*(y+1); pref_s2 = [0]*(y+1)
    qb_vals_z = [0]*y
    for k in range(y):
        idx = items_z[k]
        a, p0, qb, cntge, tie0, tieb = z_data[idx]
        s0 = a*(y - p0 - tie0)
        s2 = a*(y - p0 + cntge - tie0 - tieb)
        pref_s0[k+1] = pref_s0[k] + s0
        pref_Cz[k+1] = pref_Cz[k] + a
        pref_s2[k+1] = pref_s2[k] + s2
        qb_vals_z[k] = qb
    total_s0 = pref_s0[y]; total_Cz = pref_Cz[y]; total_s2 = pref_s2[y]

    def cost_k(k):
        # Term B
        TermB = y * prefix_Cb[k] + prefix_TermB[k]
        # Term C
        TermC = (n + y + 2*k) * (total_Cb - prefix_Cb[k])
        # Term A
        pos = bisect.bisect_left(qb_vals_n, k)
        TermA = (total_A0 - pref_A0[pos]) + k*(total_Cn - pref_Cn[pos]) + pref_A1[pos]
        # Term D
        posz = bisect.bisect_left(qb_vals_z, k)
        TermD = (total_s0 - pref_s0[posz]) + k*(total_Cz - pref_Cz[posz]) + pref_s2[posz]
        return TermA + TermB + TermC + TermD

    return cost_k, n, y, x, total_Cb

def best_cost(N, A, B, C):
    cost_k, n, y, x, total_Cb = build(N, A, B, C)
    best = None
    for k in range(x+1):
        v = cost_k(k)
        if best is None or v < best:
            best = v
    return best

from itertools import combinations
def best_two_phase(N, A, B, C):
    X = [i for i in range(N) if A[i] == 1]
    S0 = sum(C[i] for i in X)
    X_n = [i for i in X if B[i] == 0]
    X_b = [i for i in X if B[i] == 1]
    X_0 = [i for i in range(N) if A[i] == 0 and B[i] == 1]
    best = None
    for r in range(len(X_b) + 1):
        for combo in combinations(X_b, r):
            D_b = list(combo)
            D = X_n + D_b
            Ddesc = sorted(D, key=lambda i: (-C[i], i))
            w = S0
            down_cost = 0
            for i in Ddesc:
                w -= C[i]; down_cost += w
            U = sorted((D_b + X_0), key=lambda i: (C[i], i))
            up_cost = 0
            for i in U:
                w += C[i]; up_cost += w
            total = down_cost + up_cost
            if best is None or total < best:
                best = total
    return best, None
random.seed(42)
bad = 0
for trial in range(50):
    N = random.randint(1, 7)
    C = [random.randint(1, 12) for _ in range(N)]
    A = [random.randint(0, 1) for _ in range(N)]
    B = [random.randint(0, 1) for _ in range(N)]
    brute, _ = best_two_phase(N, A, B, C)
    opt = best_cost(N, A, B, C)
    if brute != opt:
        bad += 1
        print("MISMATCH brute=%s opt=%s A=%s B=%s C=%s" % (brute, opt, A, B, C))
print("mismatches:", bad)


def build_brute(N, A, B, C):
    # closed form per candidate (exact, uses explicit sort)
    X_n = [i for i in range(N) if A[i]==1 and B[i]==0]
    X_b = [i for i in range(N) if A[i]==1 and B[i]==1]
    X_0 = [i for i in range(N) if A[i]==0 and B[i]==1]
    S0 = sum(C[i] for i in range(N) if A[i]==1)
    def closed(k):
        # D_b = first k elements (descending sort)
        X_b_sorted = sorted(X_b, key=lambda i: (-C[i], i))
        D_b = X_b_sorted[:k]
        D = X_n + D_b
        U = list(D_b) + X_0
        m = len(D); L = len(U)
        W = sum(C[i] for i in X_b if i not in set(D_b))
        Dsorted = sorted(D, key=lambda i: (-C[i], i))
        r = {i: j+1 for j, i in enumerate(Dsorted)}
        down_cost = m * W + sum(C[i]*(r[i]-1) for i in D)
        Usorted = sorted(U, key=lambda i: (C[i], i))
        rp = {i: j+1 for j, i in enumerate(Usorted)}
        up_cost = L * W + sum(C[i]*(L - rp[i] + 1) for i in U)
        return down_cost + up_cost
    return closed

random.seed(1234)
badc = 0
for trial in range(30):
    N = random.randint(1, 7)
    C = [random.randint(1, 10) for _ in range(N)]
    A = [random.randint(0, 1) for _ in range(N)]
    B = [random.randint(0, 1) for _ in range(N)]
    cost_k, n, y, x, total_Cb = build(N, A, B, C)
    closed = build_brute(N, A, B, C)
    for k in range(x+1):
        a = cost_k(k)
        b = closed(k)
        if a != b:
            badc += 1
            print("k=%d opt=%d closed=%d A=%s B=%s C=%s" % (k, a, b, A, B, C))
            break
print("closed-vs-opt mismatches:", badc)
