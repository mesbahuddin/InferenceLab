from collections import defaultdict
from decimal import Decimal
import math


def summary(records):
    """{sensor: {"n", "min", "max", "mean", "p95"}}"""
    by = defaultdict(list)
    for r in records:
        by[r.sensor].append(r.value)
    out = {}
    for s, v in by.items():
        v = sorted(v)
        # nearest-rank p95: ceil(0.95 * n)-th smallest value (1-based),
        # computed exactly with Decimal to avoid float error.
        rank = math.ceil(Decimal("0.95") * len(v))
        out[s] = {"n": len(v), "min": v[0], "max": v[-1], "mean": sum(v) / len(v), "p95": v[rank - 1]}
    return out
