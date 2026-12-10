#!/usr/bin/env python3
"""local-worker: an MCP server that lets any agent hand work to a model running on this machine.

An orchestrator (Claude Code, Gemini CLI / Antigravity, OpenCode, Cursor, Pi, ...) plans and checks; the local model
does the writing. Standard MCP over stdio (JSON-RPC 2.0, one message per line), Python 3.9+ standard library only.

Tools
  local_agent   run a coding agent backed by the local model in a folder, on a task in plain words; it reads, writes
                and runs things there itself and returns its final message, the files it changed and its token use
  local_ask     one chat completion from the local model (questions, reviews, drafts); no file access
  local_status  is the local server up, which models does it serve, which agent runs, how busy is it
Prompts (for clients that offer MCP prompts as commands)
  delegate-dictate  you work out the solution and hand the local agent the algorithm or fix to implement and test
  delegate-hint     you specify and review; give the approach only once the local agent gets it wrong

Configuration (environment variables; all optional)
  LOCAL_WORKER_BASE_URL     OpenAI-compatible endpoint (llama.cpp, Ollama, LM Studio, vLLM, Strata, a cloud API)
                                                                       default http://127.0.0.1:8080/v1
  LOCAL_WORKER_MODEL        model id for local_ask                     default: the first one /models lists
  LOCAL_WORKER_API_KEY      bearer token for that endpoint             default "local"
  LOCAL_WORKER_AGENT_CMD    the agent for local_agent, as a JSON list of arguments. Placeholders: {task} (the task
                            text as one argument), {task_file} (path of a UTF-8 file holding it), {cwd}, {model}
                            (LOCAL_WORKER_MODEL). Default: Pi (pi.dev) headless, see agent_cmd()
  LOCAL_WORKER_AGENT_STDIN  "1": also send the task on the agent's stdin (for agents that read the prompt there)
  LOCAL_WORKER_PI           path to pi / pi.cmd (default: on PATH, or %USERPROFILE%\\.pi\\agent\\bin\\pi.cmd)
  LOCAL_WORKER_PI_MODEL     Pi model, e.g. "inferencelab-128k/qwen4-35b-a3b"
  LOCAL_WORKER_THINKING     Pi thinking level                          default medium
  LOCAL_WORKER_TIMEOUT      seconds per local_agent call (a call's timeout_s may only lower it)   default 1800
  LOCAL_WORKER_MAX_PARALLEL local_agent calls running at once; more wait their turn (one GPU)       default 1
  LOCAL_WORKER_MAX_OUTPUT   characters of the agent's final message returned                       default 20000
  LOCAL_WORKER_ROOTS        folders local_agent may work in, separated by os.pathsep. Unset: any folder except a
                            drive root, the home folder itself and the system folders
  LOCAL_WORKER_PROGRESS_S   seconds between progress notifications while an agent runs (keeps client timeouts that
                            reset on progress, e.g. Pi's and Gemini CLI's, from firing)       default 15
  LOCAL_WORKER_LOG_DIR      if set, each local_agent call's output and a calls.jsonl line are written here
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

VERSION = "0.2.0"
PROTOCOLS = ("2025-06-18", "2025-03-26", "2024-11-05")
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", ".mypy_cache", ".pytest_cache"}

ENV = os.environ.get


def env_int(name, default):
    try:
        return max(1, int(ENV(name, default)))
    except ValueError:
        return int(default)


BASE_URL = ENV("LOCAL_WORKER_BASE_URL", "http://127.0.0.1:8080/v1").rstrip("/")
API_KEY = ENV("LOCAL_WORKER_API_KEY", "local")
TIMEOUT = env_int("LOCAL_WORKER_TIMEOUT", "1800")
MAX_PARALLEL = env_int("LOCAL_WORKER_MAX_PARALLEL", "1")
MAX_OUTPUT = env_int("LOCAL_WORKER_MAX_OUTPUT", "20000")
PROGRESS_S = env_int("LOCAL_WORKER_PROGRESS_S", "15")
ROOTS = [Path(p).expanduser().resolve() for p in ENV("LOCAL_WORKER_ROOTS", "").split(os.pathsep) if p.strip()]
LOG_DIR = Path(ENV("LOCAL_WORKER_LOG_DIR")) if ENV("LOCAL_WORKER_LOG_DIR") else None

out_lock = threading.Lock()
state_lock = threading.Lock()
slots = threading.BoundedSemaphore(MAX_PARALLEL)
running = {}                     # request id -> Popen, so a cancel can stop it
cancelled = set()                # request ids cancelled while still waiting for a slot
busy_dirs = set()                # folders an agent is working in now
calls = [0]


def send(msg):
    with out_lock:
        sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
        sys.stdout.flush()


def log(text):
    sys.stderr.write(f"[local-worker] {text}\n")
    sys.stderr.flush()


def progress(token, done, message):
    if token is not None:
        send({"jsonrpc": "2.0", "method": "notifications/progress",
              "params": {"progressToken": token, "progress": done, "message": message}})


# ------------------------------------------------------------------ the local endpoint

def http_json(path, body=None, timeout=30):
    req = urllib.request.Request(BASE_URL + path, json.dumps(body).encode() if body is not None else None,
                                 {"Content-Type": "application/json", "Authorization": f"Bearer {API_KEY}"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def models():
    return [m.get("id") for m in http_json("/models", timeout=10).get("data", [])]


def tool_status(_args, _req_id, _token):
    lines = []
    try:
        ids = models()
        lines.append(f"Local server at {BASE_URL} is up. Models: {', '.join(ids) or '(none listed)'}.")
        ok = True
    except Exception as e:      # noqa: BLE001
        lines.append(f"Local server at {BASE_URL} is not answering: {e}")
        ok = False
    try:
        cmd, _, tmp = agent_cmd("<task>", Path.cwd())
        for p in tmp:
            os.unlink(p)
        lines.append("Agent: " + (cmd if isinstance(cmd, str) else subprocess.list2cmdline(cmd)))
    except Exception as e:      # noqa: BLE001
        lines.append(f"Agent: not usable ({e})")
    lines.append(f"Agent calls running: {len(running)} of {MAX_PARALLEL}; limit {TIMEOUT} s per call. "
                 f"Allowed folders: {', '.join(map(str, ROOTS)) if ROOTS else 'any (LOCAL_WORKER_ROOTS unset)'}.")
    return "\n".join(lines) if ok else {"error": "\n".join(lines)}


def tool_ask(args, _req_id, _token):
    prompt = args.get("prompt")
    if not isinstance(prompt, str) or not prompt.strip():
        return {"error": "prompt (a non-empty string) is required"}
    model = ENV("LOCAL_WORKER_MODEL") or (models() or [""])[0]
    msgs = ([{"role": "system", "content": args["system"]}] if args.get("system") else []) + [{"role": "user", "content": prompt}]
    t0 = time.time()
    try:
        max_tokens = int(args.get("max_tokens", 8192))
    except (TypeError, ValueError):
        return {"error": "max_tokens must be an integer"}
    try:
        r = http_json("/chat/completions", {"model": model, "messages": msgs, "max_tokens": max_tokens}, timeout=TIMEOUT)
    except urllib.error.HTTPError as e:
        return {"error": f"local server answered {e.code}: {e.read()[:500].decode(errors='replace')}"}
    except Exception as e:      # noqa: BLE001
        return {"error": f"local server at {BASE_URL} failed: {e}"}
    choice = (r.get("choices") or [{}])[0]
    text = (choice.get("message") or {}).get("content") or ""
    u = r.get("usage") or {}
    return f"{clip(text)}\n\n[local model {model}: {u.get('completion_tokens', '?')} tokens out, {time.time() - t0:.0f} s]"


# ------------------------------------------------------------------ the local agent

def pi_path():
    p = ENV("LOCAL_WORKER_PI") or shutil.which("pi")
    if not p and os.name == "nt":
        cand = Path(os.environ.get("USERPROFILE", "")) / ".pi/agent/bin/pi.cmd"
        p = str(cand) if cand.exists() else None
    return p


def cmd_safe(text):
    """cmd.exe parses a .cmd/.bat command line itself: one line, no double quotes, no %VAR% expansion."""
    return " ".join(text.split()).replace('"', "'").replace("%", " percent ")


def via_cmd_exe(argv):
    """A .cmd/.bat agent can only run through cmd.exe. /s /c "..." keeps cmd from mangling the quotes of a path with
    spaces, /d skips AutoRun; with no double quotes or % left in the arguments, | & < > ^ stay inside quotes."""
    return 'cmd /d /s /c "' + subprocess.list2cmdline(argv) + '"'


def agent_cmd(task, cwd):
    """(argv, stdin text or None, temp files to delete afterwards)."""
    tmp = []
    custom = ENV("LOCAL_WORKER_AGENT_CMD")
    if custom:
        try:
            argv = json.loads(custom)
            assert isinstance(argv, list) and argv and all(isinstance(a, str) for a in argv)
        except (ValueError, AssertionError):
            raise RuntimeError("LOCAL_WORKER_AGENT_CMD must be a JSON list of strings, e.g. "
                               '["opencode", "run", "{task}"]') from None
        via_cmd = argv[0].lower().endswith((".cmd", ".bat"))
        if any("{task_file}" in a for a in argv):
            f = tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".md", prefix="local-worker-task-", delete=False)
            f.write(task)
            f.close()
            tmp.append(f.name)
        subs = {"{task}": cmd_safe(task) if via_cmd else task, "{task_file}": tmp[0] if tmp else "",
                "{cwd}": str(cwd), "{model}": ENV("LOCAL_WORKER_MODEL", "")}
        out = []
        for a in argv:
            for k, v in subs.items():
                a = a.replace(k, v)
            out.append(a)
        if via_cmd:
            out = via_cmd_exe(out)
        return out, (task if ENV("LOCAL_WORKER_AGENT_STDIN") == "1" else None), tmp
    pi = pi_path()
    if not pi:
        raise RuntimeError("no agent: install Pi (pi.dev) or set LOCAL_WORKER_AGENT_CMD")
    cmd = [pi, "--print", "--no-session", "--no-mcp", "--no-extensions", "--no-skills", "--no-prompt-templates",
           "--no-context-files", "--mode", "json"]
    if ENV("LOCAL_WORKER_PI_MODEL"):
        cmd += ["--model", ENV("LOCAL_WORKER_PI_MODEL")]
    cmd += ["--thinking", ENV("LOCAL_WORKER_THINKING", "medium"), "--", task]
    if pi.lower().endswith((".cmd", ".bat")):
        # Going through cmd.exe would cut the task at its first newline and treat | & < > " % as shell syntax, so
        # start the launcher the .cmd shim runs (pi.dev's installer: "<node> pi-launcher.js %*") directly.
        launcher = Path(pi).with_name("pi-launcher.js")
        node = Path(os.environ.get("LOCALAPPDATA", "")) / "pi-node/current/node.exe"
        node = str(node) if node.exists() else shutil.which("node")
        if launcher.exists() and node:
            cmd = [node, str(launcher)] + cmd[1:]
        else:
            cmd = via_cmd_exe(cmd[:-1] + [cmd_safe(task)])
    return cmd, None, tmp


def folder_problem(folder):
    if not folder.is_dir():
        return f"cwd is not an existing folder: {folder}"
    if ROOTS:
        if not any(folder == r or r in folder.parents for r in ROOTS):
            return f"cwd is outside the allowed folders: {', '.join(map(str, ROOTS))}"
        return None
    home = Path.home().resolve()
    system = [Path(os.environ.get(v, "")).resolve() for v in ("SystemRoot", "ProgramFiles", "ProgramFiles(x86)")
              if os.environ.get(v)] + [Path(p) for p in ("/etc", "/usr", "/bin", "/sbin", "/System", "/Library")]
    if folder == Path(folder.anchor) or folder == home or any(folder == s or s in folder.parents for s in system):
        return (f"refusing to work in {folder}: pick a project folder (or set LOCAL_WORKER_ROOTS to the folders "
                "the agent may use)")
    return None


def snapshot(folder):
    files = {}
    for root, dirs, names in os.walk(folder):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for n in names:
            p = Path(root) / n
            try:
                st = p.stat()
            except OSError:
                continue
            files[p.relative_to(folder).as_posix()] = (st.st_mtime_ns, st.st_size)
            if len(files) > 20000:
                return files
    return files


def pi_summary(text):
    """Final message, turns, tool calls and tokens from Pi's --mode json event stream (None if it isn't one)."""
    final, turns, out_tokens, tools, errors, seen = "", 0, 0, {}, [], False
    for line in text.splitlines():
        if not line.startswith("{"):
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(ev, dict) or ev.get("type") != "message_end":
            continue
        msg = ev.get("message") or {}
        if msg.get("role") != "assistant":
            continue
        seen = True
        turns += 1
        out_tokens += (msg.get("usage") or {}).get("output", 0)
        parts = [p.get("text", "") for p in msg.get("content") or [] if p.get("type") == "text"]
        for p in msg.get("content") or []:
            if p.get("type") == "toolCall":
                tools[p.get("name")] = tools.get(p.get("name"), 0) + 1
        if parts:
            final = "".join(parts)
        if msg.get("errorMessage"):
            errors.append(str(msg["errorMessage"])[:300])
    return {"final": final, "turns": turns, "output_tokens": out_tokens, "tools": tools, "errors": errors} if seen else None


def clip(text, limit=None):
    limit = limit or MAX_OUTPUT
    if len(text) <= limit:
        return text
    head = limit // 3
    return text[:head] + f"\n\n[... {len(text) - limit} characters left out ...]\n\n" + text[-(limit - head):]


def tool_agent(args, req_id, token):
    task, cwd = args.get("task"), args.get("cwd")
    if not isinstance(task, str) or not task.strip() or not isinstance(cwd, str) or not cwd.strip():
        return {"error": "task and cwd (non-empty strings) are required"}
    folder = Path(cwd).expanduser().resolve()
    problem = folder_problem(folder)
    if problem:
        return {"error": problem}
    try:
        timeout = min(int(args.get("timeout_s") or TIMEOUT), TIMEOUT)
    except (TypeError, ValueError):
        return {"error": "timeout_s must be an integer"}
    timeout = max(timeout, 10)
    with state_lock:
        clash = [b for b in busy_dirs if b == folder or b in folder.parents or folder in b.parents]
        if clash:
            return {"error": f"another local_agent call is already working in {clash[0]}; wait for it to finish"}
        busy_dirs.add(folder)
    try:
        waited = 0
        while not slots.acquire(timeout=PROGRESS_S):          # one GPU: queue rather than run side by side
            waited += PROGRESS_S
            if req_id in cancelled:
                return {"error": "cancelled while waiting for a free agent slot"}
            progress(token, 0, f"waiting for a free agent slot ({waited} s)")
        try:
            return run_agent(task, folder, timeout, req_id, token)
        finally:
            slots.release()
    finally:
        with state_lock:
            busy_dirs.discard(folder)
        cancelled.discard(req_id)


def run_agent(task, folder, timeout, req_id, token):
    with state_lock:
        calls[0] += 1
        n = calls[0]
    try:
        cmd, stdin_text, tmp = agent_cmd(task, folder)
    except RuntimeError as e:
        return {"error": str(e)}
    before = snapshot(folder)
    t0 = time.time()
    if LOG_DIR:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
    out_path = (LOG_DIR / f"agent-{n:02d}.jsonl") if LOG_DIR else Path(tempfile.mkstemp(prefix="local-worker-out-")[1])
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")   # the task is sent as UTF-8
    if not ENV("LOCAL_WORKER_AGENT_CMD"):
        env["PI_OFFLINE"] = "1"
    status, code, started_ok = "finished", None, True
    try:
        with open(out_path, "w", encoding="utf-8") as sink:
            try:
                proc = subprocess.Popen(cmd, cwd=folder, stdout=sink, stderr=subprocess.STDOUT,
                                        stdin=subprocess.PIPE if stdin_text is not None else subprocess.DEVNULL,
                                        env=env, text=True, encoding="utf-8", errors="replace",
                                        **({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt"
                                           else {"start_new_session": True}))
            except OSError as e:
                started_ok = False
                return {"error": f"could not start the agent ({cmd if isinstance(cmd, str) else cmd[0]}): {e}"}
            running[req_id] = proc
            if stdin_text is not None:
                try:
                    proc.stdin.write(stdin_text)
                    proc.stdin.close()
                except OSError:
                    pass
            while True:
                try:
                    code = proc.wait(min(PROGRESS_S, max(1, timeout - (time.time() - t0))))
                    break
                except subprocess.TimeoutExpired:
                    if time.time() - t0 >= timeout:
                        kill(proc)
                        status = f"stopped after the {timeout} s limit"
                        break
                    progress(token, round(time.time() - t0), f"local agent working ({time.time() - t0:.0f} s)")
            if req_id in cancelled:
                status = "cancelled"
            elif status == "finished" and code != 0:
                status = f"exited with code {code}"
    finally:
        running.pop(req_id, None)
        if not started_ok and not LOG_DIR:
            tmp.append(str(out_path))
        for p in tmp:
            try:
                os.unlink(p)
            except OSError:
                pass
    output = out_path.read_text(encoding="utf-8", errors="replace")
    if not LOG_DIR:
        try:
            os.unlink(out_path)
        except OSError:
            pass
    wall = round(time.time() - t0, 1)
    after = snapshot(folder)
    added = sorted(set(after) - set(before))
    changed = sorted(k for k in set(after) & set(before) if after[k] != before[k])
    removed = sorted(set(before) - set(after))
    s = pi_summary(output)
    final = s["final"] if s else output
    record = {"call": n, "cwd": str(folder), "status": status, "wall_s": wall, "added": added, "changed": changed,
              "removed": removed, "task_chars": len(task),
              **({k: s[k] for k in ("turns", "output_tokens", "tools", "errors")} if s else {})}
    if LOG_DIR:
        with open(LOG_DIR / "calls.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(dict(record, task=task)) + "\n")
    lines = [f"Local agent {status} in {wall:.0f} s."]
    if s:
        lines.append(f"Turns {s['turns']}, {s['output_tokens']} tokens written, tools used: "
                     f"{', '.join(f'{k} {v}' for k, v in s['tools'].items()) or 'none'}.")
        if s["errors"]:
            lines.append("Errors: " + "; ".join(s["errors"]))
    for label, items in (("Added", added), ("Changed", changed), ("Removed", removed)):
        if items:
            lines.append(f"{label}: {', '.join(items[:40])}" + (f" (+{len(items) - 40} more)" if len(items) > 40 else ""))
    if not (added or changed or removed):
        lines.append("No files changed.")
    lines.append(("\nIts final message:\n" if s else "\nIts output:\n") + (clip(final.strip()) or "(empty)"))
    text = "\n".join(lines)
    return text if status == "finished" else {"error": text}


def kill(proc):
    if proc.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True)
    else:
        try:
            os.killpg(proc.pid, 9)
        except OSError:
            proc.kill()
    try:
        proc.wait(10)
    except subprocess.TimeoutExpired:
        pass


# ------------------------------------------------------------------ MCP

TOOLS = [
    {"name": "local_agent",
     "description": "Hand a piece of work to a coding agent running a local model on this machine. It works in `cwd` "
                    "with its own read, write, edit and shell tools, then reports. Give it complete, self-contained "
                    "instructions: it sees only the files in `cwd` and your task text, not your conversation. Say which "
                    "files to create or change, the exact requirements, and how to check the result (which command or "
                    "tests to run). It does best when you give it the approach (the algorithm, or where the bug is and "
                    "how to fix it). Returns its final message, the files it added, changed or removed, and its token "
                    "use; read the changed files to check them. Calls take seconds to many minutes, and run one at a "
                    "time.",
     "inputSchema": {"type": "object", "properties": {
         "task": {"type": "string", "description": "Complete instructions for the local agent."},
         "cwd": {"type": "string", "description": "Absolute path of the project folder to work in."},
         "timeout_s": {"type": "integer", "minimum": 10,
                       "description": "Optional limit in seconds (capped by the server's limit)."}},
         "required": ["task", "cwd"], "additionalProperties": False}},
    {"name": "local_ask",
     "description": "Ask the local model one question and get its answer (no file or tool access). Good for drafts, "
                    "explanations and reviews of text you paste in.",
     "inputSchema": {"type": "object", "properties": {
         "prompt": {"type": "string"}, "system": {"type": "string"},
         "max_tokens": {"type": "integer", "description": "Default 8192."}},
         "required": ["prompt"], "additionalProperties": False}},
    {"name": "local_status",
     "description": "Check that the local model server is up, list its models, and show the agent command and load.",
     "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False}},
]
HANDLERS = {"local_agent": tool_agent, "local_ask": tool_ask, "local_status": tool_status}

ROLE_COMMON = ("Delegate all writing, editing and running of code to the local_agent tool (local-worker MCP server), "
               "with cwd set to {cwd}; do not write files or run commands yourself. The local agent sees only that "
               "folder and your instructions, so make every call self-contained: the files to create or change, "
               "the requirements, and the command or tests that check the result. After each call, read the files it "
               "changed and check them against the task. Stop when the work is done and checked.")
PROMPTS = {
    "delegate-dictate": {
        "description": "You solve, the local model implements: work out the approach yourself and hand over the "
                       "algorithm or the exact fix. Fastest and most reliable (benchmarked: 49/50 vs 43-44 alone).",
        "text": "Task: {task}\n\nYou are the senior developer; a local model is your junior. " + ROLE_COMMON +
                " Work out the solution yourself first, then give the junior the algorithm, the design or the exact "
                "fix to implement and test. If its result is wrong, say precisely what to change."},
    "delegate-hint": {
        "description": "You specify and review, the local model solves; you give the approach only when it gets "
                       "stuck. Least cloud usage, slower.",
        "text": "Task: {task}\n\nYou are the senior developer; a local model is your junior. " + ROLE_COMMON +
                " First call: say what to deliver and how to verify it, but not the algorithm, approach or code. If "
                "the result is wrong, untested, or the call hit its time limit, name the problem and give a hint "
                "(the key idea, or where the bug is). If it is still wrong after that, give the algorithm or the "
                "exact fix."},
}


def prompt_list():
    return [{"name": k, "description": v["description"],
             "arguments": [{"name": "task", "description": "What to get done", "required": True},
                           {"name": "cwd", "description": "Absolute path of the project folder", "required": True}]}
            for k, v in PROMPTS.items()]


def call_tool(req_id, name, args, token):
    try:
        res = HANDLERS[name](args if isinstance(args, dict) else {}, req_id, token)
    except Exception as e:      # noqa: BLE001
        res = {"error": f"{type(e).__name__}: {e}"}
    err = isinstance(res, dict)
    send({"jsonrpc": "2.0", "id": req_id, "result": {
        "content": [{"type": "text", "text": res["error"] if err else res}], "isError": err}})


def handle(msg):
    if not isinstance(msg, dict):
        send({"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "invalid request"}})
        return
    method, req_id = msg.get("method"), msg.get("id")
    params = msg.get("params") if isinstance(msg.get("params"), dict) else {}
    if method is None:
        return                                            # a response to something we never send: ignore
    if method == "initialize":
        asked = params.get("protocolVersion")
        send({"jsonrpc": "2.0", "id": req_id, "result": {
            "protocolVersion": asked if asked in PROTOCOLS else PROTOCOLS[0],
            "capabilities": {"tools": {"listChanged": False}, "prompts": {"listChanged": False}},
            "serverInfo": {"name": "local-worker", "version": VERSION},
            "instructions": "local_agent hands implementation work to a local model's coding agent; give it complete, "
                            "self-contained instructions (ideally with the approach) and check its result."}})
    elif method == "tools/list":
        send({"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}})
    elif method == "tools/call":
        name = params.get("name")
        if name not in HANDLERS:
            send({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": f"unknown tool {name}"}})
            return
        token = (params.get("_meta") or {}).get("progressToken") if isinstance(params.get("_meta"), dict) else None
        threading.Thread(target=call_tool, args=(req_id, name, params.get("arguments") or {}, token), daemon=True).start()
    elif method == "prompts/list":
        send({"jsonrpc": "2.0", "id": req_id, "result": {"prompts": prompt_list()}})
    elif method == "prompts/get":
        p = PROMPTS.get(params.get("name"))
        a = params.get("arguments") if isinstance(params.get("arguments"), dict) else {}
        if not p:
            send({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": f"unknown prompt {params.get('name')}"}})
            return
        text = p["text"].replace("{task}", str(a.get("task") or "(describe the task)")).replace(
            "{cwd}", str(a.get("cwd") or "the project folder"))
        send({"jsonrpc": "2.0", "id": req_id, "result": {"description": p["description"],
              "messages": [{"role": "user", "content": {"type": "text", "text": text}}]}})
    elif method in ("resources/list", "resources/templates/list"):
        key = "resources" if method == "resources/list" else "resourceTemplates"
        send({"jsonrpc": "2.0", "id": req_id, "result": {key: []}})
    elif method in ("ping", "logging/setLevel"):
        send({"jsonrpc": "2.0", "id": req_id, "result": {}})
    elif method == "notifications/cancelled":
        rid = params.get("requestId")
        cancelled.add(rid)
        proc = running.get(rid)
        if proc:
            kill(proc)
    elif method.startswith("notifications/"):
        pass
    elif req_id is not None:
        send({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"method not found: {method}"}})


def main():
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    log(f"v{VERSION}, endpoint {BASE_URL}, {MAX_PARALLEL} agent call(s) at a time"
        + ("" if ROOTS else "; LOCAL_WORKER_ROOTS unset, any project folder allowed"))
    try:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                send({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}})
                continue
            for m in (msg if isinstance(msg, list) else [msg]):
                try:
                    handle(m)
                except Exception as e:      # noqa: BLE001  one bad message must not end the server
                    log(f"error handling {str(m)[:200]}: {e}")
                    if isinstance(m, dict) and m.get("id") is not None:
                        send({"jsonrpc": "2.0", "id": m["id"], "error": {"code": -32603, "message": str(e)}})
    finally:
        for proc in list(running.values()):              # the client went away: leave no agent behind
            kill(proc)


if __name__ == "__main__":
    main()
