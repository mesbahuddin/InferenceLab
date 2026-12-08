import sys
from collections import Counter

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[idx]); idx += 1
    dice = []
    for _ in range(n):
        k = int(data[idx]); idx += 1
        vals = data[idx:idx + k]; idx += k
        dice.append(vals)

    try:
        import numpy as np
        # map distinct values to column indices
        col = {}
        for vals in dice:
            for v in vals:
                if v not in col:
                    col[v] = len(col)
        v_count = len(col)
        M = np.zeros((n, v_count), dtype=np.float64)
        for i, vals in enumerate(dice):
            for v in vals:
                M[i, col[v]] += 1.0
        G = M @ M.T
        K = [len(vals) for vals in dice]
        best = 0.0
        for i in range(n):
            Ki = K[i]
            row = G[i] / Ki
            for j in range(i + 1, n):
                p = row[j] / K[j]
                if p > best:
                    best = p
        print("%.15f" % best)
    except ImportError:
        # fallback: pure python, per-value pair accumulation
        counters = [Counter(map(int, vals)) for vals in dice]
        K = [len(vals) for vals in dice]
        by_value = {}
        for i, c in enumerate(counters):
            for v, cnt in c.items():
                by_value.setdefault(v, []).append((i, cnt))
        best = 0.0
        for lst in by_value.values():
            if len(lst) < 2:
                continue
            for a in range(len(lst)):
                ia, ca = lst[a]
                ka = K[ia]
                for b in range(a + 1, len(lst)):
                    ib, cb = lst[b]
                    p = ca * cb / (ka * K[ib])
                    if p > best:
                        best = p
        print("%.15f" % best)

main()