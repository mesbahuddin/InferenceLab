#!/usr/bin/env python3
"""local-worker: an MCP server that lets any agent hand work to a model running on this machine.

An orchestrator (Claude Code, Gemini CLI / Antigravity, OpenCode, Cursor, Pi, ...) plans and checks; the local model
does the writing. Standard MCP over stdio (JSON-RPC 2.0, one message per line), Python 3.9+ standard library only.

Tools
  local_agent   run a coding agent backed by the local model in a folder, on a task in plain words; it reads, writes
                and runs things there itself and returns its final message, the files it changed and its token use
  local_ask     one chat completion from the local model (questions, reviews, drafts); no file access
  local_status  is the local server up, and which models does it serve

Configuration (environment variables; all optional)
  LOCAL_WORKER_BASE_URL     OpenAI-compatible endpoint                 default http://127.0.0.1:8080/v1
  LOCAL_WORKER_MODEL        model id for local_ask                     default: the first one /models lists
  LOCAL_WORKER_API_KEY      bearer token for that endpoint             default "local"
  LOCAL_WORKER_AGENT_CMD    the agent command for local_agent, as a JSON list; "{task}" is replaced by the task
                            default: Pi (pi.dev) headless, "pi --print --no-session --mode json [--model M]
                            [--thinking T] {task}", found on PATH or at LOCAL_WORKER_PI
  LOCAL_WORKER_PI           path to pi / pi.cmd
  LOCAL_WORKER_PI_MODEL     Pi model, e.g. "inferencelab-128k/qwen4-35b-a3b"
  LOCAL_WORKER_THINKING     Pi thinking level                          default medium
  LOCAL_WORKER_TIMEOUT      seconds per local_agent call               default 1800
  LOCAL_WORKER_ROOTS        folders local_agent may work in, separated by os.pathsep   default: any existing folder
  LOCAL_WORKER_LOG_DIR      if set, each local_agent call's output and a calls.jsonl line are written here
"""
import json
import os
import shutil
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

VERSION = "0.1.0"
PROTOCOLS = ("2025-06-18", "2025-03-26", "2024-11-05")
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", ".mypy_cache", ".pytest_cache"}

ENV = os.environ.get
BASE_URL = ENV("LOCAL_WORKER_BASE_URL", "http://127.0.0.1:8080/v1").rstrip("/")
API_KEY = ENV("LOCAL_WORKER_API_KEY", "local")
TIMEOUT = int(ENV("LOCAL_WORKER_TIMEOUT", "1800"))
ROOTS = [Path(p).resolve() for p in ENV("LOCAL_WORKER_ROOTS", "").split(os.pathsep) if p]
LOG_DIR = Path(ENV("LOCAL_WORKER_LOG_DIR")) if ENV("LOCAL_WORKER_LOG_DIR") else None

out_lock = threading.Lock()
running = {}                     # request id -> Popen, so a cancel can stop it
calls = [0]


def send(msg):
    with out_lock:
        sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
        sys.stdout.flush()


def log(text):
    sys.stderr.write(f"[local-worker] {text}\n")
    sys.stderr.flush()


# ------------------------------------------------------------------ the local endpoint

def http_json(path, body=None, timeout=30):
    req = urllib.request.Request(BASE_URL + path, json.dumps(body).encode() if body is not None else None,
                                 {"Content-Type": "application/json", "Authorization": f"Bearer {API_KEY}"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def models():
    return [m.get("id") for m in http_json("/models").get("data", [])]


def tool_status(_args):
    try:
        ids = models()
        return f"Local server at {BASE_URL} is up. Models: {', '.join(ids) or '(none listed)'}.\nAgent: {' '.join(agent_cmd('<task>'))}"
    except Exception as e:      # noqa: BLE001
        return {"error": f"Local server at {BASE_URL} is not answering: {e}"}


def tool_ask(args):
    prompt = args.get("prompt")
    if not prompt:
        return {"error": "prompt is required"}
    model = ENV("LOCAL_WORKER_MODEL") or (models() or [""])[0]
    msgs = ([{"role": "system", "content": args["system"]}] if args.get("system") else []) + [{"role": "user", "content": prompt}]
    t0 = time.time()
    r = http_json("/chat/completions", {"model": model, "messages": msgs, "max_tokens": int(args.get("max_tokens", 8192))},
                  timeout=TIMEOUT)
    choice = (r.get("choices") or [{}])[0]
    text = (choice.get("message") or {}).get("content") or ""
    u = r.get("usage") or {}
    return f"{text}\n\n[local model {model}: {u.get('completion_tokens', '?')} tokens out, {time.time() - t0:.0f} s]"


# ------------------------------------------------------------------ the local agent

def pi_path():
    p = ENV("LOCAL_WORKER_PI") or shutil.which("pi")
    if not p and os.name == "nt":
        cand = Path(os.environ.get("USERPROFILE", "")) / ".pi/agent/bin/pi.cmd"
        p = str(cand) if cand.exists() else None
    return p


def agent_cmd(task):
    custom = ENV("LOCAL_WORKER_AGENT_CMD")
    if custom:
        return [task if a == "{task}" else a.replace("{task}", task) for a in json.loads(custom)]
    pi = pi_path()
    if not pi:
        raise RuntimeError("no agent: install Pi or set LOCAL_WORKER_AGENT_CMD")
    cmd = [pi, "--print", "--no-session", "--no-mcp", "--no-extensions", "--no-skills", "--no-prompt-templates",
           "--no-context-files", "--mode", "json"]
    if ENV("LOCAL_WORKER_PI_MODEL"):
        cmd += ["--model", ENV("LOCAL_WORKER_PI_MODEL")]
    cmd += ["--thinking", ENV("LOCAL_WORKER_THINKING", "medium"), task]
    if pi.lower().endswith((".cmd", ".bat")):
        # Going through cmd.exe would cut the task at its first newline and treat | & < > as shell syntax, so start
        # the launcher the .cmd shim runs (pi.dev's installer: "<node> pi-launcher.js %*") directly when it is there.
        launcher = Path(pi).with_name("pi-launcher.js")
        node = Path(os.environ.get("LOCALAPPDATA", "")) / "pi-node/current/node.exe"
        node = str(node) if node.exists() else shutil.which("node")
        if launcher.exists() and node:
            cmd = [node, str(launcher)] + cmd[1:]
        else:
            cmd = ["cmd", "/c"] + cmd[:-1] + [" ".join(task.split())]    # last resort: one line, still shell-parsed
    return cmd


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
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") != "message_end":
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


def tool_agent(args, req_id):
    task, cwd = args.get("task"), args.get("cwd")
    if not task or not cwd:
        return {"error": "task and cwd are required"}
    folder = Path(cwd).resolve()
    if not folder.is_dir():
        return {"error": f"cwd is not an existing folder: {cwd}"}
    if ROOTS and not any(folder == r or r in folder.parents for r in ROOTS):
        return {"error": f"cwd is outside the allowed folders: {', '.join(map(str, ROOTS))}"}
    timeout = min(int(args.get("timeout_s", TIMEOUT)), TIMEOUT)
    calls[0] += 1
    n = calls[0]
    before = snapshot(folder)
    t0 = time.time()
    cmd = agent_cmd(task)
    out_path = (LOG_DIR / f"agent-{n:02d}.jsonl") if LOG_DIR else None
    if LOG_DIR:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
    sink = open(out_path, "w", encoding="utf-8") if out_path else subprocess.PIPE
    try:
        proc = subprocess.Popen(cmd, cwd=folder, stdout=sink, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                env=dict(os.environ, PI_OFFLINE="1"), text=True, encoding="utf-8", errors="replace")
        running[req_id] = proc
        try:
            stdout, _ = proc.communicate(timeout=timeout)
            status = "finished" if proc.returncode == 0 else f"exited with code {proc.returncode}"
        except subprocess.TimeoutExpired:
            kill(proc)
            stdout, status = None, f"stopped after the {timeout} s limit"
    finally:
        running.pop(req_id, None)
        if out_path:
            sink.close()
    output = out_path.read_text(encoding="utf-8", errors="replace") if out_path else (stdout or "")
    wall = round(time.time() - t0, 1)
    after = snapshot(folder)
    added = sorted(set(after) - set(before))
    changed = sorted(k for k in set(after) & set(before) if after[k] != before[k])
    removed = sorted(set(before) - set(after))
    s = pi_summary(output)
    final = s["final"] if s else output[-6000:]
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
    lines.append("\nIts final message:\n" + (final.strip() or "(empty)"))
    return "\n".join(lines)


def kill(proc):
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True)
    else:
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
                    "tests to run). Returns its final message, the files it added, changed or removed, and its token use. "
                    "Calls take seconds to many minutes.",
     "inputSchema": {"type": "object", "properties": {
         "task": {"type": "string", "description": "Complete instructions for the local agent."},
         "cwd": {"type": "string", "description": "Absolute path of the folder to work in."},
         "timeout_s": {"type": "integer", "description": "Optional limit in seconds (capped by the server's limit)."}},
         "required": ["task", "cwd"]}},
    {"name": "local_ask",
     "description": "Ask the local model one question and get its answer (no file or tool access). Good for drafts, "
                    "explanations and reviews of text you paste in.",
     "inputSchema": {"type": "object", "properties": {
         "prompt": {"type": "string"}, "system": {"type": "string"},
         "max_tokens": {"type": "integer", "description": "Default 8192."}}, "required": ["prompt"]}},
    {"name": "local_status",
     "description": "Check that the local model server is up and list its models.",
     "inputSchema": {"type": "object", "properties": {}}},
]


def call_tool(req_id, name, args):
    try:
        if name == "local_agent":
            res = tool_agent(args, req_id)
        elif name == "local_ask":
            res = tool_ask(args)
        elif name == "local_status":
            res = tool_status(args)
        else:
            send({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": f"unknown tool {name}"}})
            return
    except Exception as e:      # noqa: BLE001
        res = {"error": f"{type(e).__name__}: {e}"}
    if isinstance(res, dict):
        send({"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": res["error"]}], "isError": True}})
    else:
        send({"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": res}], "isError": False}})


def handle(msg):
    method, req_id = msg.get("method"), msg.get("id")
    if method == "initialize":
        asked = (msg.get("params") or {}).get("protocolVersion")
        send({"jsonrpc": "2.0", "id": req_id, "result": {
            "protocolVersion": asked if asked in PROTOCOLS else PROTOCOLS[0],
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": "local-worker", "version": VERSION},
            "instructions": "local_agent hands implementation work to a local model's coding agent; give it complete, "
                            "self-contained instructions and check its result."}})
    elif method == "tools/list":
        send({"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}})
    elif method == "tools/call":
        p = msg.get("params") or {}
        threading.Thread(target=call_tool, args=(req_id, p.get("name"), p.get("arguments") or {}), daemon=True).start()
    elif method == "ping":
        send({"jsonrpc": "2.0", "id": req_id, "result": {}})
    elif method == "notifications/cancelled":
        proc = running.get((msg.get("params") or {}).get("requestId"))
        if proc:
            kill(proc)
    elif req_id is not None:
        send({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"method not found: {method}"}})


def main():
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.stdin.reconfigure(encoding="utf-8")
    log(f"v{VERSION}, endpoint {BASE_URL}")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            send({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}})
            continue
        for m in msg if isinstance(msg, list) else [msg]:
            handle(m)


if __name__ == "__main__":
    main()
