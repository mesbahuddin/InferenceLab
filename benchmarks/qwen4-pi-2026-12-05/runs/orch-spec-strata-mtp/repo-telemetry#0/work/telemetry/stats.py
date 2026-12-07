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
        rank = -((-95 * n) // 100)  # ceil(0.95 * n), exact integer arithmetic
        out[s] = {"n": n, "min": v[0], "max": v[-1], "mean": sum(v) / n, "p95": v[rank - 1]}
    return out
