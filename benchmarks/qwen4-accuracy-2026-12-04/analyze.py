"""Summarises results.jsonl: pass rate per configuration and task group, tokens and time, and a paired comparison of each
configuration against the baseline (iq4-high) on the same tasks and seeds (exact McNemar test on the discordant pairs).

Usage: python -I analyze.py [results.jsonl] [baseline]
"""
import collections
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
path = HERE / (sys.argv[1] if len(sys.argv) > 1 else "results.jsonl")
base = sys.argv[2] if len(sys.argv) > 2 else "iq4-high"
log = HERE / "run.log"
if log.exists():
    lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    started = [l for l in lines if l.endswith(" requests")]
    current = started[-1].split("]")[0].strip("[") if started else "?"
    since = len(lines) - lines[::-1].index(started[-1]) if started else 0   # count only after the latest start
    done_now = sum(1 for l in lines[since:] if l.startswith(f"[{current}]") and " pass=" in l)
    print(f"progress: configuration {current} ({len(started)} started), {done_now} of "
          f"{started[-1].split()[-2] if started else '?'} requests done; last: {lines[-1][:110] if lines else '-'}\n")
rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()] if path.exists() else []
rows = [r for r in rows if r.get("pass") is not None]
if not rows:
    sys.exit("no results yet: the first rows appear when the first problems finish (hard ones take about 12 minutes)")
by = collections.defaultdict(dict)
for r in rows:
    by[r["config"]][(r["task"], r["sample"])] = r
configs = list(dict.fromkeys(r["config"] for r in rows))


def rate(rs):
    return f"{100 * sum(r['pass'] for r in rs) / len(rs):5.1f}% ({sum(r['pass'] for r in rs)}/{len(rs)})" if rs else "-"


def mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


groups = [("all", lambda r: True), ("LCB", lambda r: r["kind"] == "lcb"), ("LCB easy", lambda r: r["difficulty"] == "easy"),
          ("LCB medium", lambda r: r["difficulty"] == "medium"), ("LCB hard", lambda r: r["difficulty"] == "hard"),
          ("embedded", lambda r: r["kind"] == "emb"), ("agentic", lambda r: r["kind"] == "agent")]
print(f"{'config':18}" + "".join(f"{g:>20}" for g, _ in groups) + f"{'emb points':>12}{'tokens':>9}{'min':>7}{'cut':>5}")
for c in configs:
    rs = list(by[c].values())
    emb = [r for r in rs if r["kind"] == "emb"]
    pts = sum(r.get("must_hit", 0) for r in emb) / max(1, sum(r.get("must_total", 0) for r in emb))
    toks = sum(r.get("tokens") or 0 for r in rs) / len(rs)
    mins = sum(r.get("wall_s") or 0 for r in rs) / 60 / 2   # two slots
    cut = sum(r.get("finish") == "length" for r in rs)
    print(f"{c:18}" + "".join(f"{rate([r for r in rs if f(r)]):>20}" for _, f in groups)
          + f"{100 * pts:11.1f}%{toks:9.0f}{mins:7.0f}{cut:5}")

if base in by:
    print(f"\npaired against {base} (same tasks and seeds):")
    for c in configs:
        if c == base:
            continue
        keys = by[c].keys() & by[base].keys()
        b = sum(by[c][k]["pass"] and not by[base][k]["pass"] for k in keys)
        w = sum(by[base][k]["pass"] and not by[c][k]["pass"] for k in keys)
        print(f"  {c:18} n={len(keys):3}  wins {b:2}  losses {w:2}  net {b - w:+3}  McNemar p={mcnemar(b, w):.3f}")

print("\nagentic: tool calls and tool errors per episode")
for c in configs:
    ag = [r for r in by[c].values() if r["kind"] == "agent"]
    if ag:
        print(f"  {c:18} calls {sum(r['tool_calls'] for r in ag) / len(ag):5.1f}  errors "
              f"{sum(r['tool_errors'] for r in ag) / len(ag):4.1f}  turn limit hit {sum(r.get('finish') == 'max_turns' for r in ag)}")

print("\nembedded and agentic tasks (passes, then answer-key points for embedded):")
tasks = sorted({k[0] for c in configs for k in by[c] if by[c][k]["kind"] in ("emb", "agent")})
print(f"{'task':26}" + "".join(f"{c:>12}" for c in configs))
for t in tasks:
    cells = []
    for c in configs:
        rs = [r for k, r in by[c].items() if k[0] == t]
        cells.append(f"{sum(r['pass'] for r in rs)}/{len(rs)} {sum(r.get('must_hit', 0) for r in rs)}/{sum(r.get('must_total', 0) for r in rs)}" if rs else "-")
    print(f"{t:26}" + "".join(f"{x:>12}" for x in cells))
