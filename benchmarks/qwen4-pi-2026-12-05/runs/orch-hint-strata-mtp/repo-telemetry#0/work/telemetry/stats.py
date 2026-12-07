from collections import defaultdict
from decimal import Decimal


def summary(records):
    """{sensor: {"n", "min", "max", "mean", "p95"}}"""
    by = defaultdict(list)
    for r in records:
        by[r.sensor].append(r.value)
    out = {}
    for s, v in by.items():
        v = sorted(v)
        rank = int((Decimal("0.95") * len(v)).to_integral_value(rounding="ROUND_CEILING"))
        rank = max(1, min(rank, len(v)))
        out[s] = {"n": len(v), "min": v[0], "max": v[-1], "mean": sum(v) / len(v), "p95": v[rank - 1]}
    return out
