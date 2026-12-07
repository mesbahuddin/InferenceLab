import math
from collections import defaultdict


def summary(records):
    """{sensor: {"n", "min", "max", "mean", "p95"}}"""
    by = defaultdict(list)
    for r in records:
        by[r.sensor].append(r.value)
    out = {}
    for s, v in by.items():
        v = sorted(v)
        n = len(v)
        # nearest-rank 95th percentile: ceil(0.95 * n)-th smallest (1-based)
        p95 = v[math.ceil(0.95 * n) - 1]
        out[s] = {"n": n, "min": v[0], "max": v[-1], "mean": sum(v) / n, "p95": p95}
    return out