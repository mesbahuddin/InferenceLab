"""Offline self-test of local_worker_mcp.py: no model and no GPU. Starts the server as an MCP client would, with a fake
agent (this file, run with --fake-agent) in place of Pi, and checks the protocol, task passing (argument, file, stdin,
a .cmd wrapper on Windows), limits, queueing, progress, cancelling, folder checks, output clipping and clean-up.

Usage: python -I selftest.py          (prints one line per check, exit code 1 if any fails)
"""
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SERVER = HERE / "local_worker_mcp.py"
TRICKY = 'line 1: "quoted" | pipe & amp < > ^caret %PATH% !bang! `tick` $HOME\nline 2: ünïcödé ✓\n\nline 4: -dash'


def fake_agent():
    """argv: --fake-agent <mode> [task or task file]. Records what it got, then acts on words in the task."""
    mode = sys.argv[2]
    if mode == "argv":
        task = sys.argv[3]
    elif mode == "file":
        task = Path(sys.argv[3]).read_text(encoding="utf-8")
    else:
        sys.stdin.reconfigure(encoding="utf-8")
        task = sys.stdin.read()
    Path("received.txt").write_text(task, encoding="utf-8")
    Path("pid.txt").write_text(str(os.getpid()), encoding="utf-8")
    if "SLEEP" in task:
        time.sleep(float(task.split("SLEEP")[1].split()[0]))
    if "BIG" in task:
        print("x" * 100000)
    print("done: " + task.splitlines()[0][:60])
    sys.exit(3 if "FAIL" in task else 0)


class Server:
    def __init__(self, **env):
        e = dict(os.environ, LOCAL_WORKER_PROGRESS_S="1", LOCAL_WORKER_BASE_URL="http://127.0.0.1:9/v1")
        e.update({k: v for k, v in env.items()})
        self.p = subprocess.Popen([sys.executable, "-I", str(SERVER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, text=True, encoding="utf-8", env=e)
        self.seq, self.inbox, self.lock = 0, [], threading.Lock()
        threading.Thread(target=self.reader, daemon=True).start()
        self.rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "1"}})
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def reader(self):
        for line in self.p.stdout:
            with self.lock:
                self.inbox.append(json.loads(line))

    def send(self, msg):
        self.p.stdin.write((msg if isinstance(msg, str) else json.dumps(msg)) + "\n")
        self.p.stdin.flush()

    def start(self, method, params=None):
        with self.lock:
            self.seq += 1
            rid = self.seq
        self.send({"jsonrpc": "2.0", "id": rid, "method": method, **({"params": params} if params is not None else {})})
        return rid

    def wait(self, rid, timeout=60):
        t0 = time.time()
        while time.time() - t0 < timeout:
            with self.lock:
                for m in self.inbox:
                    if m.get("id") == rid and ("result" in m or "error" in m):
                        return m
            time.sleep(0.05)
        raise TimeoutError(f"no answer to {rid}")

    def rpc(self, method, params=None, timeout=60):
        return self.wait(self.start(method, params), timeout)

    def agent(self, task, cwd, timeout=60, **extra):
        r = self.rpc("tools/call", {"name": "local_agent", "arguments": dict(task=task, cwd=str(cwd), **extra)}, timeout)
        return r["result"]["isError"], r["result"]["content"][0]["text"]

    def progress(self, token):
        with self.lock:
            return [m for m in self.inbox if m.get("method") == "notifications/progress"
                    and m["params"]["progressToken"] == token]

    def close(self):
        try:
            self.p.stdin.close()
        except OSError:
            pass
        try:
            self.p.wait(15)
        except subprocess.TimeoutExpired:
            self.p.kill()


results = []


def check(name, ok, detail=""):
    ok = bool(ok)
    results.append(ok)
    print(f"{'ok  ' if ok else 'FAIL'} {name}" + (f"  ({detail})" if detail and not ok else ""))


def alive(pid):
    if os.name == "nt":
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True).stdout
        return str(pid) in out
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def agent_cmd(mode, extra=None):
    return json.dumps([sys.executable, "-I", str(Path(__file__).resolve()), "--fake-agent", mode] + (extra or []))


def main():
    base = Path(tempfile.mkdtemp(prefix="lw-selftest-"))
    dirs = {n: base / n for n in ("a", "b", "c", "d", "e", "f", "g", "h")}
    for d in dirs.values():
        d.mkdir()
    roots = str(base)

    # ---- protocol
    s = Server(LOCAL_WORKER_AGENT_CMD=agent_cmd("argv", ["{task}"]), LOCAL_WORKER_ROOTS=roots)
    init = s.rpc("initialize", {"protocolVersion": "1999-01-01"})
    check("initialize falls back to a supported protocol", init["result"]["protocolVersion"] == "2025-06-18")
    tools = [t["name"] for t in s.rpc("tools/list")["result"]["tools"]]
    check("tools/list", tools == ["local_agent", "local_ask", "local_status"], tools)
    prompts = [p["name"] for p in s.rpc("prompts/list")["result"]["prompts"]]
    check("prompts/list", prompts == ["delegate-dictate", "delegate-hint"], prompts)
    g = s.rpc("prompts/get", {"name": "delegate-hint", "arguments": {"task": "fix X", "cwd": "D:/p"}})
    txt = g["result"]["messages"][0]["content"]["text"]
    check("prompts/get fills task and cwd", "fix X" in txt and "D:/p" in txt)
    check("resources/list is empty", s.rpc("resources/list")["result"] == {"resources": []})
    check("ping", s.rpc("ping")["result"] == {})
    check("unknown method -> -32601", s.rpc("bogus/method")["error"]["code"] == -32601)
    check("unknown tool -> -32602", s.rpc("tools/call", {"name": "nope", "arguments": {}})["error"]["code"] == -32602)
    s.send("{not json")
    time.sleep(0.3)
    with s.lock:
        parse_err = any(m.get("error", {}).get("code") == -32700 for m in s.inbox)
    check("bad JSON -> parse error, server lives on", parse_err and s.rpc("ping")["result"] == {})
    s.send(json.dumps([{"jsonrpc": "2.0", "id": 900, "method": "ping"}, {"jsonrpc": "2.0", "id": 901, "method": "ping"}]))
    check("batch request", s.wait(900)["result"] == {} and s.wait(901)["result"] == {})
    st = s.rpc("tools/call", {"name": "local_status", "arguments": {}})["result"]
    check("local_status reports a down server as an error", st["isError"] and "not answering" in st["content"][0]["text"])
    ask = s.rpc("tools/call", {"name": "local_ask", "arguments": {"prompt": ""}})["result"]
    check("local_ask rejects an empty prompt", ask["isError"])

    # ---- task passing
    err, text = s.agent(TRICKY, dirs["a"])
    got = (dirs["a"] / "received.txt").read_text(encoding="utf-8")
    check("task as argument arrives byte for byte", not err and got == TRICKY, repr(got[:80]))
    check("result lists the files the agent added", "Added: pid.txt, received.txt" in text, text[:200])
    err, text = s.agent("FAIL on purpose", dirs["a"])
    check("non-zero exit -> isError", err and "exited with code 3" in text, text[:120])
    err, text = s.agent("x", dirs["a"], timeout_s="soon")
    check("bad timeout_s -> isError", err and "integer" in text)
    for label, cwd in (("missing folder", base / "nope"), ("outside LOCAL_WORKER_ROOTS", Path(tempfile.gettempdir()))):
        err, text = s.agent("x", cwd)
        check(f"refuses {label}", err, text[:120])
    err, text = s.agent("", dirs["a"])
    check("refuses an empty task", err)
    s.close()

    s = Server(LOCAL_WORKER_AGENT_CMD=agent_cmd("file", ["{task_file}"]), LOCAL_WORKER_ROOTS=roots)
    err, _ = s.agent(TRICKY, dirs["b"])
    check("{task_file} placeholder", not err and (dirs["b"] / "received.txt").read_text(encoding="utf-8") == TRICKY)
    leftovers = list(Path(tempfile.gettempdir()).glob("local-worker-task-*"))
    check("task file deleted afterwards", not leftovers, leftovers[:2])
    s.close()

    s = Server(LOCAL_WORKER_AGENT_CMD=agent_cmd("stdin"), LOCAL_WORKER_AGENT_STDIN="1", LOCAL_WORKER_ROOTS=roots)
    err, _ = s.agent(TRICKY, dirs["c"])
    got = (dirs["c"] / "received.txt").read_text(encoding="utf-8")
    check("task on stdin", not err and got == TRICKY, repr(got[:80]))
    s.close()

    if os.name == "nt":
        wrapper = base / "fake agent.cmd"
        wrapper.write_text(f'@"{sys.executable}" -I "{Path(__file__).resolve()}" --fake-agent argv %*\r\n', encoding="utf-8")
        s = Server(LOCAL_WORKER_AGENT_CMD=json.dumps([str(wrapper), "{task}"]), LOCAL_WORKER_ROOTS=roots)
        err, text = s.agent(TRICKY, dirs["d"])
        got = (dirs["d"] / "received.txt").read_text(encoding="utf-8") if (dirs["d"] / "received.txt").exists() else ""
        check(".cmd agent gets the task in one piece (flattened, no shell syntax run)",
              not err and got.startswith("line 1:") and "line 4: -dash" in got, (text[:150], got[:120]))
        s.close()

    # ---- limits, queueing, progress, cancel, clean-up
    s = Server(LOCAL_WORKER_AGENT_CMD=agent_cmd("argv", ["{task}"]), LOCAL_WORKER_ROOTS=roots, LOCAL_WORKER_MAX_OUTPUT="5000")
    err, text = s.agent("BIG output", dirs["e"])
    check("long output clipped", not err and len(text) < 7000 and "characters left out" in text, len(text))
    rid = s.start("tools/call", {"name": "local_agent", "_meta": {"progressToken": "tok1"},
                                 "arguments": {"task": "SLEEP 30", "cwd": str(dirs["e"]), "timeout_s": 10}})
    time.sleep(2)
    busy = s.agent("x", dirs["e"])
    check("second call in the same folder refused", busy[0] and "already working" in busy[1], busy[1][:100])
    rid2 = s.start("tools/call", {"name": "local_agent", "_meta": {"progressToken": "tok2"},
                                  "arguments": {"task": "quick", "cwd": str(dirs["f"])}})
    r = s.wait(rid, 40)["result"]
    check("timeout stops the agent -> isError", r["isError"] and "stopped after the 10 s limit" in r["content"][0]["text"])
    check("progress notifications while running", len(s.progress("tok1")) >= 5, len(s.progress("tok1")))
    r2 = s.wait(rid2, 30)["result"]
    waits = [m for m in s.progress("tok2") if "waiting" in m["params"]["message"]]
    check("a second folder waits for the one slot, then runs", not r2["isError"] and waits, (r2, len(waits)))
    pid = int((dirs["e"] / "pid.txt").read_text())
    check("timed-out agent process is gone", not alive(pid))

    rid = s.start("tools/call", {"name": "local_agent", "arguments": {"task": "SLEEP 60", "cwd": str(dirs["g"])}})
    time.sleep(2)
    s.send({"jsonrpc": "2.0", "method": "notifications/cancelled", "params": {"requestId": rid}})
    r = s.wait(rid, 20)["result"]
    pid = int((dirs["g"] / "pid.txt").read_text())
    check("cancel stops the agent", r["isError"] and "cancelled" in r["content"][0]["text"] and not alive(pid),
          r["content"][0]["text"][:100])

    s.start("tools/call", {"name": "local_agent", "arguments": {"task": "SLEEP 60", "cwd": str(dirs["h"])}})
    time.sleep(2)
    pid = int((dirs["h"] / "pid.txt").read_text())
    s.close()
    time.sleep(1)
    check("client disconnect stops the agent and the server", s.p.poll() is not None and not alive(pid))

    s = Server(LOCAL_WORKER_AGENT_CMD=agent_cmd("argv", ["{task}"]))
    err, text = s.agent("x", Path.home())
    check("without LOCAL_WORKER_ROOTS: refuses the home folder", err and "refusing" in text, text[:120])
    err, text = s.agent("x", Path(Path.home().anchor))
    check("without LOCAL_WORKER_ROOTS: refuses a drive root", err and "refusing" in text, text[:120])
    s.close()

    s = Server(LOCAL_WORKER_AGENT_CMD="not json")
    err, text = s.agent("x", dirs["a"])
    check("bad LOCAL_WORKER_AGENT_CMD -> clear error", err and "JSON list" in text, text[:120])
    s.close()

    print(f"\n{sum(results)}/{len(results)} checks passed")
    return 0 if all(results) else 1


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--fake-agent":
        fake_agent()
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.exit(main())
