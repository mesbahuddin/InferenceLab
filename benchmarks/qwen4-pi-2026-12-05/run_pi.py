"""Qwen4 35B-A3B accuracy through Pi: the launcher's engine against Strata 0.2.26 + MTP, on the same tasks.

Pi runs headless (pi --print, its own system prompt and its read/bash/edit/write tools, thinking "medium" = Qwen effort
"high", the 128K provider) in a fresh folder per task, and its result is graded from the files it leaves:

  lcb    16 LiveCodeBench problems (10 medium, 6 hard) from the 2026-12-04 study: PROBLEM in TASK.md, sample tests in
         samples/, deliverable solution.py; graded by the study's lcb_harness on all public and private tests
  emb    the study's 11 embedded-C tasks: stand-in headers in include/board.h, arm-none-eabi-gcc available;
         deliverable answer.c and/or answer.md; graded by the study's grade_embedded (compile + answer-key regexes)
  repo   6 small Python repositories with a bug and a feature (repo_tasks.py); graded by hidden unittest tests

Engines, each started on port 8080 at 128K (the port Pi's InferenceLab providers use):
  unsloth     Unsloth llama.cpp b12966 with the launcher's Qwen4 arguments (f16 KV, MoE cache auto, warm-up)
  strata-mtp  Strata 0.2.26 server + engine 0.1.74 on our UD-IQ4_XS, int8 KV, MTP drafter (configs from
              ..\\qwen4-engines-2026-12-05\\strata_prep.py)
  strata-loop the same with Strata's Loop add-on (2 passes over the middle layers), no MTP (2026-12-06)

Usage: python -I run_pi.py [--engines unsloth,strata-mtp] [--tasks id,...] [--samples-lcb 1] [--samples 2]
Results append to results.jsonl (one row per engine, task, sample; rows already there are skipped).
"""
import argparse
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB = HERE.parent.parent
STUDY = HERE.parent / "qwen4-accuracy-2026-12-04"
ENGINES_DIR = HERE.parent / "qwen4-engines-2026-12-05"
sys.path[:0] = [str(HERE), str(STUDY)]          # -I leaves these off sys.path; both hold only our own files
import repo_tasks  # noqa: E402
import run_accuracy as RA  # noqa: E402

PORT = 8080
URL = f"http://127.0.0.1:{PORT}"
PI = Path(os.environ["USERPROFILE"]) / ".pi/agent/bin/pi.cmd"
PI_MODEL = "inferencelab-128k/qwen4-35b-a3b"
PI_TIMEOUT = 30 * 60
Q = LAB / "models/qwen4"
STRATA_PY = Path(os.environ["LOCALAPPDATA"]) / "Strata/components/control/0.1.70/python/python.exe"
STRATA_SERVER = LAB / "downloads/strata-0.2.26/src/terminal/serve/server.py"
GCC = RA.GCC.as_posix()
RUNS = HERE / "runs"
PROMPT = "Read TASK.md in the current folder and do the task it describes. Work in this folder only."


def unsloth_cmd():
    exe = LAB / "engines/unsloth-b12966-mix-e49c75f/llama-server.exe"
    model = Q / "UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf"
    # Profile.cs for qwen4-35b, Default thinking, 128K, the 4070 Ti SUPER's systems.json values (f16 KV at 128K)
    return [str(exe), "--model", str(model), "--mmproj", str(Q / "mmproj-BF16.gguf"), "--alias", "qwen4-35b-a3b",
            "--ctx-size", "131072", "--parallel", "1", "--fit", "on", "--fit-target", "768", "--moe-cache-mib", "auto",
            "--flash-attn", "on", "--cache-type-k", "f16", "--cache-type-v", "f16", "--cache-ram", "0", "--jinja",
            "--temp", "1.0", "--top-p", "0.95", "--top-k", "20", "--min-p", "0", "--spec-type", "none",
            "--no-reasoning-preserve", "--host", "127.0.0.1", "--port", str(PORT)]


def strata_cmd(case):
    return [str(STRATA_PY), "-u", str(STRATA_SERVER), "--engine", "strata", "--config", str(ENGINES_DIR / "configs" / f"{case}.json"),
            "--parallel", "1", "--shutdown-timeout", "3", "--host", "127.0.0.1", "--port", str(PORT)]


ENGINES = {"unsloth": unsloth_cmd, "strata-mtp": lambda: strata_cmd("strata-gguf-int8-mtp-128k"),
           "strata": lambda: strata_cmd("strata-gguf-int8-128k"),
           # Strata's own Loop add-on (downloads\strata-qwen4-hf\Qwen4-35B-A3B-Loop.safetensors), 2 passes, no MTP
           "strata-loop": lambda: strata_cmd("strata-gguf-int8-loop-128k"),
           # ISTA DASLab's GSQ-RCO IQ3_XXS (3.25 bpw) on the launcher's engine; no vision part (2026-12-06)
           "gsq-unsloth": lambda: gsq_unsloth_cmd(),
    # GSQ on Strata + MTP (2026-12-07): the six 2-bit down projections as Q8_0 on the released engine (gsq8d), or the
    # file as published on engine 0.1.74 + Niko1221/Strata#7896 built here (gsqpr); configs in ..\qwen4-gsq-2026-12-06
    "strata-gsq8d-mtp": lambda: gsq_strata_cmd("strata-gsq8d-int8-mtp-128k"),
    "strata-gsqpr-mtp": lambda: gsq_strata_cmd("strata-gsqpr-int8-mtp-128k"),
    # the 5 Dec strata-mtp setup again, unchanged, as a fresh run (2026-12-07): new rows and run folders
    "strata-mtp-r2": lambda: strata_cmd("strata-gguf-int8-mtp-128k")}


def gsq_strata_cmd(case):
    cmd = strata_cmd(case)
    cmd[cmd.index("--config") + 1] = str(HERE.parent / "qwen4-gsq-2026-12-06" / "configs" / f"{case}.json")
    return cmd


def gsq_unsloth_cmd():
    cmd = unsloth_cmd()
    cmd[cmd.index("--model") + 1] = str(Q / "GSQ-RCO-IQ3_XXS/Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf")
    i = cmd.index("--mmproj")
    del cmd[i:i + 2]
    return cmd


# ---------------------------------------------------------------- tasks

def lcb_tasks():
    tasks = RA.load_lcb()
    public = {}
    with open(RA.LCB_FILE, encoding="utf-8") as f:
        for line in f:
            p = json.loads(line)
            public[f"lcb-{p['question_id']}"] = (len(json.loads(p["public_test_cases"])), p["question_content"], p["starter_code"])
    rng = random.Random(20261205)
    picked = []
    for level, n in (("medium", 10), ("hard", 6)):
        picked += rng.sample(sorted((t for t in tasks if t["difficulty"] == level), key=lambda t: t["id"]), n)
    for t in picked:
        n_public, question, starter = public[t["id"]]
        t.update(kind="lcb", question=question, starter=starter, public=t["tests"][:n_public])
    return picked


def emb_tasks():
    return [dict(t, kind="emb") for t in RA.load_embedded()]


def all_tasks():
    return lcb_tasks() + emb_tasks() + [dict(t, kind="repo", difficulty="repo") for t in repo_tasks.TASKS]


def setup_lcb(t, work):
    md = [f"# Programming problem\n\n{t['question']}\n"]
    s = work / "samples"
    s.mkdir()
    if t["testtype"] == "stdin":
        for i, case in enumerate(t["public"], 1):
            (s / f"{i}.in").write_text(case["input"], encoding="utf-8", newline="\n")
            (s / f"{i}.out").write_text(case["output"], encoding="utf-8", newline="\n")
        md.append("## What to deliver\n\nWrite a complete Python 3 program to `solution.py`. It reads the input from stdin "
                  "and writes the answer to stdout.\n\nThe sample tests are in `samples/` (`1.in` with its expected output "
                  "`1.out`, and so on). Check your program on them before you finish, for example "
                  "`python solution.py < samples/1.in`.\n")
    else:
        (s / "samples.json").write_text(json.dumps(t["public"], indent=1), encoding="utf-8", newline="\n")
        md.append("## What to deliver\n\nWrite `solution.py` containing this starter code, completed:\n\n"
                  f"```python\n{t['starter']}\n```\n\nThe grader loads solution.py, creates `Solution()` and calls "
                  f"`{t['func_name']}` with the arguments of each test. In `samples/samples.json` each test's `input` has "
                  "one JSON value per line (the arguments in order) and `output` is the JSON of the expected result. "
                  "Check your code on them before you finish.\n")
    md.append("The grader also runs hidden tests with larger inputs under a time limit, so the solution must be efficient.\n")
    (work / "TASK.md").write_text("\n".join(md), encoding="utf-8", newline="\n")


def setup_emb(t, work):
    prompt = t["prompt"].replace("Give the complete C code in one ```c code block.", "").rstrip()
    md = [f"# Task\n\n{prompt}\n"]
    if t["header"] is not None:
        (work / "include").mkdir()
        (work / "include/board.h").write_text("#pragma once\n" + t["header"], encoding="utf-8", newline="\n")
        md.append("## What to deliver\n\nWrite the complete C code to `answer.c` (you may add an explanation in "
                  "`answer.md`). The declarations the task says are already included are in `include/board.h` "
                  "(stand-ins for CMSIS, HAL and FreeRTOS); start answer.c with `#include \"board.h\"`. You can check "
                  f"that it compiles for the target with:\n\n    \"{GCC}\" -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra "
                  "-Iinclude -c answer.c -o answer.o\n")
    elif t["code_only"]:
        md.append("## What to deliver\n\nWrite the complete C code to `answer.c` and your explanation to `answer.md`.\n")
    else:
        md.append("## What to deliver\n\nWrite your answer to `answer.md` (Markdown; put any code in fenced ```c blocks).\n")
    (work / "TASK.md").write_text("\n".join(md), encoding="utf-8", newline="\n")


def setup_repo(t, work):
    repo_tasks.write_repo(t, work)
    (work / "TASK.md").write_text(f"# Task\n\n{t['prompt']}\n\nThe tests are in `tests/` (run them with "
                                  "`python -m unittest discover -s tests -t .`). Change the code in place; you may add "
                                  "tests.\n", encoding="utf-8", newline="\n")


def read(p):
    return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else None


def grade(t, work, final_text):
    if t["kind"] == "lcb":
        code = read(work / "solution.py")
        return RA.grade_lcb(t, f"```python\n{code}\n```" if code is not None else final_text), code is not None
    if t["kind"] == "emb":
        c, md = read(work / "answer.c"), read(work / "answer.md")
        if c is None and md is None:
            return RA.grade_embedded(t, final_text), False
        text = (md or "") + (f"\n\n```c\n{c}\n```\n" if c is not None else "")
        return RA.grade_embedded(t, text), True
    return repo_tasks.grade_repo(t, work), True


# ---------------------------------------------------------------- engine

def wait_ready(proc, limit=900):
    start = time.perf_counter()
    while True:
        if proc.poll() is not None:
            raise RuntimeError(f"server exited with {proc.returncode}")
        try:
            d = json.load(urllib.request.urlopen(URL + "/v1/models", timeout=3))
            if d.get("data"):
                try:                                    # Strata's server answers /v1/models before the engine is loaded
                    h = json.load(urllib.request.urlopen(URL + "/health", timeout=3))
                    if isinstance(h, dict) and str(h.get("status", "ok")).lower() not in ("ok", "ready"):
                        raise ValueError(h.get("status"))
                except urllib.error.HTTPError:
                    pass
                return round(time.perf_counter() - start, 1)
        except Exception:
            pass
        if time.perf_counter() - start > limit:
            raise RuntimeError("server did not become ready")
        time.sleep(1)


def warm_up():
    body = {"messages": [{"role": "user", "content": "Write a Python function that parses a CSV line with quoted fields, "
                          "with a docstring and three tests."}], "max_tokens": 256, "model": "qwen4-35b-a3b"}
    req = urllib.request.Request(URL + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=600).read()


def kill_tree(pid):
    subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)


TMP = Path(os.environ["TEMP"])   # Pi's Git Bash maps /tmp here, shared by every task


def keep_tmp(events_path, since, dest):
    """Moves the /tmp files this task wrote (named in its tool calls, changed since it started) into its run folder,
    so the next task starts with none of them."""
    names = set(re.findall(r"/tmp/([A-Za-z0-9_.-]+)", events_path.read_text(encoding="utf-8", errors="replace")))
    for n in sorted(names - {"claude"}):
        # a real file name only: "..." or "x." would resolve to the temp folder itself on Windows
        if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*[A-Za-z0-9_]|[A-Za-z0-9_]", n) or ".." in n:
            continue
        src = TMP / n
        if src.resolve().parent != TMP.resolve():
            continue
        try:
            if src.exists() and src.stat().st_mtime >= since:
                dest.mkdir(exist_ok=True)
                shutil.move(str(src), str(dest / n))
        except OSError as error:
            print(f"  could not move /tmp/{n}: {error}", flush=True)


def start_engine(name):
    for exe in ("llama-server.exe", "strata.exe", "strata-q4-lite.exe"):
        if exe.lower() in subprocess.run(["tasklist"], capture_output=True, text=True).stdout.lower():
            raise RuntimeError(f"{exe} is already running: close the launcher's model first")
    cmd = ENGINES[name]()
    log = open(RUNS / f"{name}.engine.log", "a", encoding="utf-8")
    proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, cwd=Path(cmd[0]).parent,
                            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    print(f"[{name}] ready in {wait_ready(proc)} s", flush=True)
    warm_up()
    return proc, log


def stop_engine(proc, log):
    kill_tree(proc.pid)
    try:
        proc.wait(30)
    except subprocess.TimeoutExpired:
        pass
    for exe in ("llama-server.exe", "strata.exe", "strata-q4-lite.exe"):
        subprocess.run(["taskkill", "/IM", exe, "/F"], capture_output=True)
    log.close()


# ---------------------------------------------------------------- Pi

def run_pi(work, events_path):
    env = dict(os.environ, PI_OFFLINE="1")
    cmd = ["cmd", "/c", str(PI), "--print", "--no-session", "--no-mcp", "--no-extensions", "--no-skills",
           "--no-prompt-templates", "--no-context-files", "--mode", "json", "--model", PI_MODEL, "--thinking", "medium", PROMPT]
    t0 = time.perf_counter()
    with open(events_path, "w", encoding="utf-8") as out:
        proc = subprocess.Popen(cmd, cwd=work, stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env=env)
        try:
            code = proc.wait(PI_TIMEOUT)
        except subprocess.TimeoutExpired:
            kill_tree(proc.pid)
            code = "timeout"
    return code, round(time.perf_counter() - t0, 1)


def summarise_events(path):
    """Final assistant text, tool calls, turns and token usage from Pi's JSON event stream."""
    final, tools, turns, usage, errors = "", {}, 0, {"input": 0, "output": 0}, []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            if line.strip():
                errors.append(line.strip()[:200])
            continue
        if ev.get("type") == "message_end":
            msg = ev.get("message") or {}
            if msg.get("role") != "assistant":
                continue
            turns += 1
            u = msg.get("usage") or {}
            usage["input"] = max(usage["input"], u.get("input", 0) + u.get("cacheRead", 0))
            usage["output"] += u.get("output", 0)
            text = []
            for part in msg.get("content") or []:
                if part.get("type") == "text":
                    text.append(part.get("text", ""))
                elif part.get("type") == "toolCall":
                    tools[part.get("name")] = tools.get(part.get("name"), 0) + 1
            if text:
                final = "".join(text)
            if msg.get("stopReason") in ("error", "aborted") or msg.get("errorMessage"):
                errors.append(str(msg.get("errorMessage") or msg.get("stopReason"))[:300])
    return {"final": final, "tools": tools, "turns": turns, "context_tokens": usage["input"], "output_tokens": usage["output"],
            "errors": errors[:5]}


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--engines", default="unsloth,strata-mtp")
    ap.add_argument("--tasks", default="")
    ap.add_argument("--samples-lcb", type=int, default=1)
    ap.add_argument("--samples", type=int, default=2, help="samples per embedded and repo task")
    ap.add_argument("--out", default="results.jsonl")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    tasks = all_tasks()
    if a.tasks:
        want = a.tasks.split(",")
        tasks = [t for t in tasks if t["id"] in want]
    if a.list:
        for t in tasks:
            print(t["kind"], t["difficulty"], t["id"])
        return
    RUNS.mkdir(exist_ok=True)
    out = HERE / a.out
    done = set()
    if out.exists():
        for line in out.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            done.add((r["engine"], r["task"], r["sample"]))
    for engine in a.engines.split(","):
        todo = [(t, s) for t in tasks for s in range(a.samples_lcb if t["kind"] == "lcb" else a.samples)
                if (engine, t["id"], s) not in done]
        if not todo:
            continue
        proc, log = start_engine(engine)
        try:
            for t, s in todo:
                run_dir = RUNS / engine / f"{t['id']}#{s}"
                if run_dir.exists():
                    shutil.rmtree(run_dir)
                work = run_dir / "work"
                work.mkdir(parents=True)
                {"lcb": setup_lcb, "emb": setup_emb, "repo": setup_repo}[t["kind"]](t, work)
                t_start = time.time()
                code, wall = run_pi(work, run_dir / "events.jsonl")
                keep_tmp(run_dir / "events.jsonl", t_start - 1, run_dir / "tmp")
                ev = summarise_events(run_dir / "events.jsonl")
                (run_dir / "final.md").write_text(ev["final"], encoding="utf-8")
                try:
                    g, from_file = grade(t, work, ev["final"])
                except Exception as error:
                    g, from_file = {"pass": False, "error": f"grader: {error}"[:300]}, None
                row = {"engine": engine, "task": t["id"], "sample": s, "kind": t["kind"], "difficulty": t["difficulty"],
                       "pass": bool(g.get("pass")), "exit": code, "wall_s": wall, "from_file": from_file,
                       **{k: ev[k] for k in ("turns", "tools", "context_tokens", "output_tokens", "errors")},
                       "grade": {k: v for k, v in g.items() if k != "pass"}}
                with open(out, "a", encoding="utf-8") as f:
                    f.write(json.dumps(row) + "\n")
                print(f"[{engine}] {t['id']}#{s}: {'PASS' if row['pass'] else 'fail'}  {wall:.0f} s  turns {ev['turns']}  "
                      f"out {ev['output_tokens']}  {ev['errors'][:1] or ''}", flush=True)
                if proc.poll() is not None:
                    raise RuntimeError("engine exited")
        finally:
            stop_engine(proc, log)


if __name__ == "__main__":
    main()
