"""Regrades the embedded rows of results.jsonl from the saved answers (answers/<config>/<task>#<sample>.md) with the
current grader and task checks, so a grader fix applies to rows that are already done. Rows appended while it runs
are kept. Agentic rows are replayed from their saved transcripts. LiveCodeBench rows are left as they are.

Usage: python -I regrade.py
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_accuracy as ra   # noqa: E402

import agentic_tasks as ag   # noqa: E402

TASKS = {t["id"]: t for t in ra.load_embedded()}
AGENT = {t["id"]: t for t in ag.TASKS}
RESULTS = HERE / "results.jsonl"
FIELDS = ("pass", "compiled", "error", "must_hit", "must_total", "missed", "must_not_hit")


def regrade_agent(row, changes):
    """Replays the saved transcript's tool calls on a fresh mock and applies the current check to the final answer."""
    path = HERE / "answers" / row["config"] / f"{row['task']}#{row['sample']}.json"
    if not path.exists() or row["task"] not in AGENT:
        return row
    task = AGENT[row["task"]]
    env = ag.make_env(task)
    messages = json.loads(path.read_text(encoding="utf-8"))
    for m in messages:
        for tc in m.get("tool_calls") or []:
            try:
                args = json.loads(tc["function"].get("arguments") or "{}")
                if isinstance(args, dict):
                    env.call(tc["function"]["name"], args)
            except (ValueError, KeyError):
                pass
    last = messages[-1] if messages else {}
    final = (last.get("content") or "") if last.get("role") == "assistant" and not last.get("tool_calls") else ""
    ok, note = task["check"](env, final)
    if ok != row["pass"]:
        changes.append(f"{row['config']:18} {row['task']}#{row['sample']}: pass {row['pass']} -> {ok} {note}")
    row["pass"] = ok
    row.pop("error", None)
    if note:
        row["error"] = note
    return row


def regrade(line, changes):
    if not line.strip():
        return line
    row = json.loads(line)
    if row.get("kind") == "agent" and row.get("pass") is not None:
        return json.dumps(regrade_agent(row, changes))
    if row.get("kind") != "emb" or row.get("pass") is None or row["task"] not in TASKS:
        return line
    path = HERE / "answers" / row["config"] / f"{row['task']}#{row['sample']}.md"
    if not path.exists():
        return line
    answer = re.sub(r"\A<thinking>\n[\s\S]*?\n</thinking>\n\n", "", path.read_text(encoding="utf-8"), count=1)
    new = ra.grade_embedded(TASKS[row["task"]], answer)
    before = (row.get("pass"), row.get("must_hit"))
    for f in FIELDS:
        row.pop(f, None)
    row.update(new)
    if before != (row.get("pass"), row.get("must_hit")):
        changes.append(f"{row['config']:18} {row['task']}#{row['sample']}: pass {before[0]} -> {row['pass']}, "
                       f"points {before[1]} -> {row['must_hit']}/{row['must_total']}")
    return json.dumps(row)


lines = RESULTS.read_text(encoding="utf-8").splitlines()
changes = []
out = [regrade(l, changes) for l in lines]
# Rows the runner appended meanwhile: regrade them too, then replace the file in one step.
now = RESULTS.read_text(encoding="utf-8").splitlines()
out += [regrade(l, changes) for l in now[len(lines):]]
tmp = RESULTS.with_suffix(".tmp")
tmp.write_text("\n".join(out) + "\n", encoding="utf-8")
tmp.replace(RESULTS)
print("\n".join(changes) or "no changes")
print(f"{len(changes)} rows changed")
