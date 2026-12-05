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
        p95_idx = math.ceil(0.95 * n) - 1  # 1-based nearest-rank, converted to 0-based
        out[s] = {"n": n, "min": v[0], "max": v[-1], "mean": sum(v) / n, "p95": v[p95_idx]}
    return out
