"""Qwen4 35B-A3B accuracy test: LiveCodeBench (graded by running the code) plus embedded-C tasks (graded by
arm-none-eabi-gcc and answer-key regexes). Each configuration starts the engine with the launcher's Qwen4 arguments
(except --parallel 2 and a 128K context, 64K per slot), sends a warm-up, then runs every task with the same seeds.

Usage: python -I run_accuracy.py [--configs a,b] [--tasks id,id] [--limit n] [--out results.jsonl]
Results are appended to results.jsonl, one row per (config, task, sample); rows already there are skipped, so a stopped
run resumes. Answers are kept under answers/<config>/.
"""
import argparse
import base64
import concurrent.futures as futures
import hashlib
import json
import pickle
import random
import re
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))   # -I leaves the script folder off sys.path; this folder holds only our own files
import embedded_tasks  # noqa: E402
import s2_tasks  # noqa: E402
import agentic_tasks  # noqa: E402

LAB = HERE.parent.parent
EXE = LAB / "engines/unsloth-b12966-mix-e49c75f/llama-server.exe"
QDIR = LAB / "models/qwen4"
LCB_FILE = LAB / "datasets/livecodebench/test6.jsonl"
GCC = Path(r"C:\ST\STM32CubeCLT_1.22.0\GNU-tools-for-STM32\bin\arm-none-eabi-gcc.exe")
PORT = 18081
URL = f"http://127.0.0.1:{PORT}"
MAX_TOKENS = 49152
THINK = ["--temp", "1.0", "--top-p", "0.95", "--top-k", "20", "--min-p", "0"]
OFF = ["--temp", "0.7", "--top-p", "0.8", "--top-k", "20", "--min-p", "0"]

# name: (quant, reasoning args, sampling args); the launcher's Default level sends no reasoning args (template default high).
CONFIGS = {
    "iq4-high":    ("UD-IQ4_XS", [], THINK),
    "iq4-low":     ("UD-IQ4_XS", ["--reasoning", "on", "--reasoning-effort", "low"], THINK),
    "iq4-xhigh":   ("UD-IQ4_XS", ["--reasoning", "on", "--reasoning-effort", "xhigh"], THINK),
    "q4kxl-high":  ("UD-Q4_K_XL", [], THINK),
    "iq4-off-pp":  ("UD-IQ4_XS", ["--reasoning", "off"], OFF + ["--presence-penalty", "1.5"]),
    "iq4-off":     ("UD-IQ4_XS", ["--reasoning", "off"], OFF),
    # Keeps earlier turns' thinking in the prompt; only multi-turn (agentic) tasks can show a difference.
    "iq4-high-preserve": ("UD-IQ4_XS", ["--reasoning-preserve"], THINK),
    # High with a thinking cap: at 24,576 thinking tokens the engine inserts the launcher's budget message, so the model
    # writes its answer instead of using up max_tokens (8 of 20 hard problems hit 49K on iq4-high).
    "iq4-high-cap24k": ("UD-IQ4_XS", ["--reasoning-budget", "24576", "--reasoning-budget-message",
                                      "I have finished planning. Now I will write the complete response and tool calls."], THINK),
}
LCB_PICK = {"easy": 10, "medium": 30, "hard": 20}
EMBEDDED_SAMPLES = 2
AGENT_SAMPLES = 3
AGENT_TURN_TOKENS = 32768


# ---------------------------------------------------------------- tasks

class _NoClasses(pickle.Unpickler):
    def find_class(self, module, name):
        raise pickle.UnpicklingError(f"refused {module}.{name}")


def _private_tests(blob):
    try:
        return json.loads(blob)
    except json.JSONDecodeError:
        raw = zlib.decompress(base64.b64decode(blob.encode()))
        import io
        return json.loads(_NoClasses(io.BytesIO(raw)).load())


LCB_SYSTEM = ("You are an expert Python programmer. You will be given a question (problem specification) and will generate "
              "a correct Python program that matches the specification and passes all tests.")


def lcb_prompt(p):
    text = f"### Question:\n{p['question_content']}\n\n"
    if p["starter_code"].strip():
        text += ("### Format: You will use the following starter code to write the solution to the problem and enclose "
                 f"your code within delimiters.\n```python\n{p['starter_code']}\n```\n\n")
    else:
        text += ("### Format: Read the inputs from stdin solve the problem and write the answer to stdout (do not directly "
                 "test on the sample inputs). Enclose your code within delimiters as follows. Ensure that when the python "
                 "program runs, it reads the inputs, runs the algorithm and writes output to STDOUT.\n"
                 "```python\n# YOUR CODE HERE\n```\n\n")
    return text + "### Answer: (use the provided format with backticks)\n"


def load_lcb():
    rows = []
    with open(LCB_FILE, encoding="utf-8") as f:
        for line in f:
            p = json.loads(line)
            rows.append({k: p[k] for k in ("question_id", "question_title", "platform", "difficulty", "starter_code",
                                           "question_content", "public_test_cases", "private_test_cases", "metadata")})
    rng = random.Random(20261204)
    picked = []
    for level, n in LCB_PICK.items():
        pool = sorted((r for r in rows if r["difficulty"] == level), key=lambda r: r["question_id"])
        picked += rng.sample(pool, n)
    tasks = []
    for p in picked:
        tests = json.loads(p["public_test_cases"]) + _private_tests(p["private_test_cases"])
        meta = json.loads(p["metadata"] or "{}")
        tasks.append({"id": f"lcb-{p['question_id']}", "kind": "lcb", "difficulty": p["difficulty"], "platform": p["platform"],
                      "system": LCB_SYSTEM, "prompt": lcb_prompt(p), "samples": 1,
                      "testtype": tests[0]["testtype"], "func_name": meta.get("func_name"),
                      "tests": [{"input": t["input"], "output": t["output"]} for t in tests]})
    (HERE / "lcb-selection.json").write_text(json.dumps(
        [{"id": t["id"], "difficulty": t["difficulty"], "platform": t["platform"], "tests": len(t["tests"])} for t in tasks],
        indent=1), encoding="utf-8")
    return tasks


def load_embedded():
    return [dict(t, kind="emb", difficulty="embedded", platform="embedded", system=None, samples=EMBEDDED_SAMPLES)
            for t in embedded_tasks.TASKS + s2_tasks.TASKS]


def load_agentic():
    return [dict(t, kind="agent", difficulty="agent", platform=t["server"], system=None, samples=AGENT_SAMPLES)
            for t in agentic_tasks.TASKS]


# ---------------------------------------------------------------- grading

def last_block(text, langs):
    blocks = re.findall(r"```[ \t]*([\w+#-]*)[^\n]*\n(.*?)```", text, re.S)
    wanted = [b for lang, b in blocks if lang.lower() in langs]
    if wanted:
        return wanted[-1]
    return blocks[-1][1] if blocks else None


def code_blocks(text, langs):
    """All fenced blocks in the wanted languages (else all blocks), in order: answers often split their code."""
    blocks = re.findall(r"```[ \t]*([\w+#-]*)[^\n]*\n(.*?)```", text, re.S)
    return [b for lang, b in blocks if lang.lower() in langs] or [b for _, b in blocks]


def grade_lcb(task, answer):
    code = last_block(answer, {"python", "py", "python3"})
    if code is None:
        return {"pass": False, "error": "no code block"}
    with tempfile.TemporaryDirectory(prefix="lcb-") as tmp:
        job = Path(tmp) / "job.json"
        job.write_text(json.dumps({"code": code, "testtype": task["testtype"], "func_name": task["func_name"],
                                   "tests": task["tests"]}), encoding="utf-8")
        limit = min(240, 6 * len(task["tests"]))
        try:
            run = subprocess.run([sys.executable, "-I", str(HERE / "lcb_harness.py"), str(job)], cwd=tmp,
                                 capture_output=True, text=True, timeout=limit, stdin=subprocess.DEVNULL)
            last = (run.stdout.strip().splitlines() or ["{}"])[-1]
            r = json.loads(last) if last.startswith("{") else {"error": (run.stderr or run.stdout)[-400:]}
        except subprocess.TimeoutExpired:
            r = {"error": f"timeout {limit} s"}
        except json.JSONDecodeError:
            r = {"error": "bad harness output"}
    total = r.get("total", len(task["tests"]))
    return {"pass": r.get("passed") == total and total > 0, "tests_passed": r.get("passed"), "tests": total,
            "failed_at": r.get("failed_at"), "error": r.get("error")}


STD_HEADERS = {"stdint.h", "stddef.h", "stdbool.h", "stdio.h", "string.h", "stdlib.h", "inttypes.h", "limits.h", "assert.h"}


def strip_comments(code):
    return re.sub(r"//[^\n]*|/\*.*?\*/", " ", code, flags=re.S)


STD_INCLUDES = "#include <stdint.h>\n#include <stddef.h>\n#include <stdbool.h>\n"


def compile_c(header, code):
    """Compile for Cortex-M4 with arm-none-eabi-gcc; returns (ok, error lines)."""
    # The prompt says the declarations are already included; drop the model's own non-standard includes.
    body = "\n".join(l for l in code.splitlines()
                     if not (re.match(r"\s*#\s*include\s*[<\"]([^>\"]+)", l)
                             and re.match(r"\s*#\s*include\s*[<\"]([^>\"]+)", l).group(1) not in STD_HEADERS))
    with tempfile.TemporaryDirectory(prefix="emb-") as tmp:
        src = Path(tmp) / "answer.c"
        src.write_text(header + "\n" + body + "\n", encoding="utf-8")
        run = subprocess.run([str(GCC), "-mcpu=cortex-m4", "-mthumb", "-std=gnu11", "-c", "-Wall", "-Wextra", "-Wformat=2",
                              "-Werror=format", "-Werror=implicit-function-declaration", "-Werror=int-conversion",
                              "-Werror=incompatible-pointer-types", "-o", str(Path(tmp) / "answer.o"), str(src)],
                             capture_output=True, text=True, timeout=60)
    return run.returncode == 0, " | ".join(l.split("answer.c:")[-1] for l in run.stderr.splitlines() if "error" in l)[:600]


def grade_embedded(task, answer):
    langs = {"c", "cpp", "c++", "h"}
    code = last_block(answer, langs)
    blocks = code_blocks(answer, langs)
    result = {"compiled": None}
    if task["header"] is not None:
        if code is None:
            return {"pass": False, "error": "no code block", "must_hit": 0, "must_total": len(task["must"])}
        # Try the last block, then the others from longest to shortest, each with the given header and then on its own
        # (answers that define the registers themselves clash with the header). The first block that compiles is the
        # answer's main code; if none does, the last block is.
        ok, first_error, main = False, None, code
        for candidate in dict.fromkeys([code, *sorted(blocks, key=len, reverse=True)]):
            for header in (task["header"], STD_INCLUDES):
                ok, error = compile_c(header, candidate)
                first_error = first_error or error
                if ok:
                    break
            if ok:
                main = candidate
                break
        result["compiled"] = ok
        if not ok:
            result["error"] = first_error
    else:
        main = max(blocks, key=len) if blocks else ""
    # Key points are checked on all of the answer's code blocks together, since answers often split their code; the
    # forbidden patterns only on the main block, since answers often quote the original bug or show other code.
    target = strip_comments("\n".join(blocks)) if task["code_only"] else answer
    hits = [bool(re.search(m, target)) for m in task["must"]]
    bad = [m for m in task["must_not"] if re.search(m, strip_comments(main) if task["code_only"] else answer)]
    result.update(must_hit=sum(hits), must_total=len(hits), missed=[m for m, h in zip(task["must"], hits) if not h][:6],
                  must_not_hit=bad)
    result["pass"] = all(hits) and not bad and result["compiled"] is not False
    return result


# ---------------------------------------------------------------- engine

def engine_args(name, quant, reasoning, sampling):
    model = QDIR / quant / f"Qwen4-35B-A3B-{quant}-00001-of-00002.gguf"
    return [str(EXE), "--model", str(model), "--mmproj", str(QDIR / "mmproj-BF16.gguf"), "--alias", "qwen4-35b-a3b",
            "--ctx-size", "131072", "--parallel", "2", "--fit", "on", "--fit-target", "768", "--moe-cache-mib", "auto",
            "--flash-attn", "on", "--cache-type-k", "f16", "--cache-type-v", "f16", "--cache-ram", "0", "--jinja",
            *sampling, *reasoning, "--spec-type", "none",
            *([] if "--reasoning-preserve" in reasoning else ["--no-reasoning-preserve"]), "--host", "127.0.0.1", "--port", str(PORT)]


def post(body, timeout=3600):
    req = urllib.request.Request(URL + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def start_engine(name, args):
    logs = HERE / "logs"
    logs.mkdir(exist_ok=True)
    log = open(logs / f"{name}.log", "w", encoding="utf-8")
    proc = subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT, cwd=EXE.parent,
                            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    start = time.perf_counter()
    while True:
        if proc.poll() is not None:
            raise RuntimeError(f"engine exited with {proc.returncode}; see logs/{name}.log")
        try:
            urllib.request.urlopen(URL + "/v1/models", timeout=3).read()
            break
        except Exception:
            if time.perf_counter() - start > 900:
                proc.kill()
                raise RuntimeError("engine did not start in 15 min")
            time.sleep(1)
    post({"messages": [{"role": "user", "content": "Write a Python function that parses a CSV line with quoted fields, "
                                                   "with a docstring and three tests."}], "max_tokens": 256})
    print(f"[{name}] engine up in {time.perf_counter() - start:.0f} s", flush=True)
    return proc, log


def stop_engine(proc, log):
    proc.terminate()
    try:
        proc.wait(30)
    except subprocess.TimeoutExpired:
        proc.kill()
    log.close()
    time.sleep(4)


# ---------------------------------------------------------------- run

def seed_of(task_id, sample):
    return int(hashlib.sha256(f"{task_id}#{sample}".encode()).hexdigest()[:8], 16)


def run_one(name, task, sample, lock, out):
    messages = ([{"role": "system", "content": task["system"]}] if task["system"] else []) + \
               [{"role": "user", "content": task["prompt"]}]
    row = {"config": name, "task": task["id"], "sample": sample, "kind": task["kind"], "difficulty": task["difficulty"],
           "platform": task["platform"]}
    start = time.perf_counter()
    if task["kind"] == "agent":
        try:
            r = agentic_tasks.run_episode(post, task, seed_of(task["id"], sample), AGENT_TURN_TOKENS)
            folder = HERE / "answers" / name
            folder.mkdir(parents=True, exist_ok=True)
            (folder / f"{task['id']}#{sample}.json").write_text(json.dumps(r.pop("transcript"), indent=1), encoding="utf-8")
            row.update(r, wall_s=round(time.perf_counter() - start, 1))
            if not r["pass"]:
                row["error"] = r["note"]
        except Exception as error:
            row.update(wall_s=round(time.perf_counter() - start, 1), **{"pass": None}, error=f"request: {error}"[:400])
        with lock:
            with open(out, "a", encoding="utf-8") as f:
                f.write(json.dumps(row) + "\n")
            print(f"[{name}] {task['id']}#{sample} pass={row.get('pass')} tokens={row.get('tokens')} calls={row.get('tool_calls')} "
                  f"{row['wall_s']} s" + (f" note={row.get('error')!r}"[:120] if not row.get("pass") else ""), flush=True)
        return
    try:
        obj = post({"messages": messages, "max_tokens": MAX_TOKENS, "seed": seed_of(task["id"], sample)})
        msg = obj["choices"][0]["message"]
        answer, thinking = msg.get("content") or "", msg.get("reasoning_content") or ""
        timings, usage = obj.get("timings") or {}, obj.get("usage") or {}
        row.update(finish=obj["choices"][0].get("finish_reason"), prompt_tokens=usage.get("prompt_tokens"),
                   tokens=usage.get("completion_tokens"), thinking_chars=len(thinking), answer_chars=len(answer),
                   decode_tps=round(timings.get("predicted_per_second") or 0, 1))
        folder = HERE / "answers" / name
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{task['id']}#{sample}.md").write_text(
            (f"<thinking>\n{thinking}\n</thinking>\n\n" if thinking else "") + answer, encoding="utf-8")
        row["wall_s"] = round(time.perf_counter() - start, 1)
        row.update(grade_lcb(task, answer) if task["kind"] == "lcb" else grade_embedded(task, answer))
    except Exception as error:
        row.update(wall_s=round(time.perf_counter() - start, 1), **{"pass": None}, error=f"request: {error}"[:400])
    with lock:
        with open(out, "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        print(f"[{name}] {task['id']}#{sample} pass={row.get('pass')} tokens={row.get('tokens')} {row['wall_s']} s"
              + (f" err={str(row.get('error'))[:80]!r}" if row.get("error") and not row.get("pass") else ""), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--configs", default=",".join(CONFIGS))
    ap.add_argument("--tasks", default="")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", default="results.jsonl")
    a = ap.parse_args()
    out = HERE / a.out
    tasks = load_agentic() + load_embedded() + load_lcb()
    if a.tasks:
        keep = set(a.tasks.split(","))
        tasks = [t for t in tasks if t["id"] in keep or t["kind"] in keep or t["difficulty"] in keep]
    if a.limit:
        tasks = tasks[:a.limit]
    done = set()
    if out.exists():
        for line in out.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if "request:" not in str(r.get("error")):
                done.add((r["config"], r["task"], r["sample"]))
    lock = threading.Lock()
    for name in a.configs.split(","):
        jobs = [(t, s) for t in tasks for s in range(t["samples"]) if (name, t["id"], s) not in done]
        if not jobs:
            continue
        quant, reasoning, sampling = CONFIGS[name]
        print(f"[{name}] {len(jobs)} requests", flush=True)
        proc, log = start_engine(name, engine_args(name, quant, reasoning, sampling))
        try:
            # Long tasks first so the two slots finish together.
            jobs.sort(key=lambda j: {"hard": 0, "medium": 1, "embedded": 2, "agent": 2, "easy": 3}[j[0]["difficulty"]])
            with futures.ThreadPoolExecutor(2) as pool:
                list(pool.map(lambda j: run_one(name, j[0], j[1], lock, out), jobs))
        finally:
            stop_engine(proc, log)


if __name__ == "__main__":
    main()
