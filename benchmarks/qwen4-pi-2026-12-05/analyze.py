"""Summarises results.jsonl: pass rate per engine and task kind, paired comparison (McNemar exact) and cost.

Usage: python -I analyze.py [results.jsonl]
"""
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = [json.loads(l) for l in open(HERE / (sys.argv[1] if len(sys.argv) > 1 else "results.jsonl"), encoding="utf-8")]
engines = list(dict.fromkeys(r["engine"] for r in rows))
GROUPS = [("all", lambda r: True), ("lcb medium", lambda r: r["kind"] == "lcb" and r["difficulty"] == "medium"),
          ("lcb hard", lambda r: r["kind"] == "lcb" and r["difficulty"] == "hard"),
          ("embedded", lambda r: r["kind"] == "emb"), ("repo", lambda r: r["kind"] == "repo")]


def pct(xs):
    return f"{100 * sum(xs) / len(xs):5.1f}% ({sum(xs)}/{len(xs)})" if xs else "-"


print(f"{'group':12}" + "".join(f"{e:>22}" for e in engines))
for name, keep in GROUPS:
    print(f"{name:12}" + "".join(f"{pct([r['pass'] for r in rows if r['engine'] == e and keep(r)]):>22}" for e in engines))

print("\ncost per run (median)")
for e in engines:
    rs = [r for r in rows if r["engine"] == e]
    print(f"  {e:12} wall {statistics.median(r['wall_s'] for r in rs):6.0f} s   turns {statistics.median(r['turns'] for r in rs):4.0f}   "
          f"output tokens {statistics.median(r['output_tokens'] for r in rs):7.0f}   total wall {sum(r['wall_s'] for r in rs) / 3600:.2f} h   "
          f"no file {sum(1 for r in rs if r['from_file'] is False)}   timeouts {sum(1 for r in rs if r['exit'] == 'timeout')}   "
          f"errors {sum(1 for r in rs if r['errors'])}")

if len(engines) >= 2:
    a, b = engines[:2]
    by = defaultdict(dict)
    for r in rows:
        by[(r["task"], r["sample"])][r["engine"]] = r["pass"]
    pairs = [(v[a], v[b]) for v in by.values() if a in v and b in v]
    only_a = sum(1 for x, y in pairs if x and not y)
    only_b = sum(1 for x, y in pairs if y and not x)
    n = only_a + only_b
    p = min(1.0, 2 * sum(math.comb(n, k) for k in range(0, min(only_a, only_b) + 1)) / 2 ** n) if n else 1.0
    print(f"\npaired ({len(pairs)} runs): only {a} passed {only_a}, only {b} passed {only_b}, McNemar exact p = {p:.3f}")
    for (task, s), v in sorted(by.items()):
        if a in v and b in v and v[a] != v[b]:
            print(f"  {task}#{s}: {a} {'PASS' if v[a] else 'fail'}, {b} {'PASS' if v[b] else 'fail'}")
