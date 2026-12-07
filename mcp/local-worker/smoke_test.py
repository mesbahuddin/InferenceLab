"""Talks to local_worker_mcp.py over stdio as an MCP client would: initialize, list tools, status, one question, one
small agent job in a scratch folder. Needs the local model server already running (LOCAL_WORKER_* as for the server).

Usage: python -I smoke_test.py <scratch folder>
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
folder = Path(sys.argv[1]).resolve()
folder.mkdir(parents=True, exist_ok=True)
proc = subprocess.Popen([sys.executable, "-I", str(HERE / "local_worker_mcp.py")], stdin=subprocess.PIPE,
                        stdout=subprocess.PIPE, text=True, encoding="utf-8", env=os.environ)
seq = [0]


def rpc(method, params=None, notify=False):
    msg = {"jsonrpc": "2.0", "method": method, **({"params": params} if params is not None else {})}
    if not notify:
        seq[0] += 1
        msg["id"] = seq[0]
    proc.stdin.write(json.dumps(msg) + "\n")
    proc.stdin.flush()
    if notify:
        return None
    while True:
        r = json.loads(proc.stdout.readline())
        if r.get("id") == seq[0]:
            return r


init = rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "smoke", "version": "1"}})
print("initialize:", init["result"]["serverInfo"], init["result"]["protocolVersion"])
rpc("notifications/initialized", notify=True)
print("tools:", [t["name"] for t in rpc("tools/list")["result"]["tools"]])
for name, args in (("local_status", {}),
                   ("local_ask", {"prompt": "In one sentence: what does a ring buffer's head index point to?", "max_tokens": 2048}),
                   ("local_agent", {"cwd": str(folder), "task": "Create add.py with a function add(a, b) that returns a + b, "
                                    "and test_add.py with a unittest test for it. Run `python -m unittest test_add` and "
                                    "make sure it passes."})):
    t0 = time.time()
    r = rpc("tools/call", {"name": name, "arguments": args})
    res = r.get("result") or {}
    print(f"\n== {name} ({time.time() - t0:.0f} s, isError={res.get('isError')}) ==")
    print((res.get("content") or [{}])[0].get("text", r)[:1500])
proc.stdin.close()
proc.wait(10)
print("\nfiles:", sorted(p.name for p in folder.iterdir()))
