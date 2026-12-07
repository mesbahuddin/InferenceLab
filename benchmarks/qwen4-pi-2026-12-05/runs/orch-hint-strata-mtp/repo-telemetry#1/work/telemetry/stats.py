from collections import defaultdict
from math import ceil


def summary(records):
    """{sensor: {"n", "min", "max", "mean", "p95"}}"""
    by = defaultdict(list)
    for r in records:
        by[r.sensor].append(r.value)
    out = {}
    for s, v in by.items():
        v = sorted(v)
        n = len(v)
        # nearest-rank p95: ceil(0.95*n)-th smallest (1-based);
        # use integer math to avoid float issues (e.g. 0.95*20).
        rank = -((-19 * n) // 20)  # ceil(0.95*n) = ceil(19*n/20)
        out[s] = {"n": n, "min": v[0], "max": v[-1], "mean": sum(v) / n, "p95": v[rank - 1]}
    return out
