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
        p95 = v[max(0, math.ceil(0.95 * len(v)) - 1)]
        out[s] = {"n": len(v), "min": v[0], "max": v[-1], "mean": sum(v) / len(v), "p95": p95}
    return out
