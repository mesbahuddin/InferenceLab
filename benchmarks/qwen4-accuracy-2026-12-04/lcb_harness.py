"""Runs one LiveCodeBench solution against its tests in a separate process (started by grade.py).

Usage: python -I lcb_harness.py <job.json>
job.json: {"code": str, "testtype": "stdin" | "functional", "func_name": str | null, "tests": [{"input", "output"}]}
Prints one JSON line: {"passed": n, "total": n, "failed_at": i | null, "error": str | null}.
Stops at the first failing test. The caller enforces the overall time limit by killing this process.
"""
import io
import json
import math
import sys
import traceback


def same_text(got, want):
    a, b = got.strip().split(), want.strip().split()
    if a == b:
        return True
    if len(a) != len(b):
        return False
    for x, y in zip(a, b):
        if x == y:
            continue
        try:
            fx, fy = float(x), float(y)
        except ValueError:
            return False
        if not math.isclose(fx, fy, rel_tol=1e-6, abs_tol=1e-6):
            return False
    return True


def same_value(got, want):
    if isinstance(got, float) or isinstance(want, float):
        try:
            return math.isclose(float(got), float(want), rel_tol=1e-6, abs_tol=1e-6)
        except (TypeError, ValueError):
            return False
    if isinstance(got, (list, tuple)) and isinstance(want, (list, tuple)):
        return len(got) == len(want) and all(same_value(g, w) for g, w in zip(got, want))
    return got == want


def run_stdin(code, test):
    data = test["input"].encode()
    stdin = io.TextIOWrapper(io.BytesIO(data), encoding="utf-8")
    out = io.StringIO()
    old_in, old_out = sys.stdin, sys.stdout
    sys.stdin, sys.stdout = stdin, out
    try:
        exec(compile(code, "solution", "exec"), {"__name__": "__main__"})
    except SystemExit:
        pass
    finally:
        sys.stdin, sys.stdout = old_in, old_out
    return same_text(out.getvalue(), test["output"])


def run_functional(code, func_name, test):
    prelude = ("from typing import *\nfrom collections import *\nfrom itertools import *\nfrom functools import *\n"
               "from heapq import *\nfrom bisect import *\nimport math, string, re, random\n")
    namespace = {"__name__": "solution"}
    exec(compile(prelude + code, "solution", "exec"), namespace)
    solution = namespace["Solution"]()
    args = [json.loads(line) for line in test["input"].split("\n") if line.strip()]
    got = getattr(solution, func_name)(*args)
    return same_value(got, json.loads(test["output"]))


def main():
    job = json.load(open(sys.argv[1], encoding="utf-8"))
    sys.setrecursionlimit(1_000_000)
    result = {"passed": 0, "total": len(job["tests"]), "failed_at": None, "error": None}
    for i, test in enumerate(job["tests"]):
        try:
            ok = run_stdin(job["code"], test) if job["testtype"] == "stdin" else run_functional(job["code"], job["func_name"], test)
        except Exception:
            ok = False
            result["error"] = traceback.format_exc()[-400:]
        if not ok:
            result["failed_at"] = i
            break
        result["passed"] += 1
    sys.__stdout__.write(json.dumps(result) + "\n")


if __name__ == "__main__":
    main()
