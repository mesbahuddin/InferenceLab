"""InferenceLab live dashboard: what the benchmarks are doing right now, without asking.

Reads only local files and tools, every few seconds:
  Only what is running now is shown.
  - Pi runs: the "[engine] task#n: PASS|fail" lines of benchmarks\\*\\*.log, the per-task folders in runs\\<engine>\\
    (start times, for the ETA)
  - speed tests: benchmarks\\*\\engines.jsonl
  - the engine working now: the newest *.engine.log / engine.log (benchmarks and the launcher's run folders)
  - hardware: nvidia-smi, free RAM, engine processes
  - downloads: files under downloads\\ and models\\ that are still growing

Serves http://127.0.0.1:8765 (this PC only). Usage: python -I tools\\dashboard\\dashboard.py [--port 8765]
"""
import ctypes
import json
import os
import re
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
BENCH = LAB / "benchmarks"
LAUNCHER_RUNS = Path(os.environ.get("LOCALAPPDATA", "")) / "InferenceLab" / "Runs"
PORT = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8765
PI_TASKS = {"lcb": 16, "emb": 22, "repo": 12}           # the 50-task Pi set (../benchmarks/qwen4-pi-2026-12-05)
LINE = re.compile(r"^\[(?P<engine>[^\]]+)\] (?P<task>[\w.-]+)#(?P<sample>\d+): (?P<result>PASS|fail)\s+(?P<s>\d+) s\s+turns (?P<turns>\d+)\s+out (?P<out>\d+)")
DONE = re.compile(r"done: ([\d,]+) tokens in (\d+) s \(([\d.]+) tok/s\)")
LIVE = re.compile(r"(thinking|answering|writing a tool call[^:]*|reading the prompt): ([\d,]+) of[^,]*tokens, ([\d.]+) tok/s")
HIT = re.compile(r"expert cache ([\d.]+)% hit")


def kind(task):
    return "lcb" if task.startswith("lcb-") else "repo" if task.startswith("repo-") else "emb"


def tail(path, n=200_000):
    try:
        with open(path, "rb") as f:
            f.seek(0, 2)
            size = f.tell()
            f.seek(max(0, size - n))
            return f.read().decode("utf-8", "replace")
    except OSError:
        return ""


def age(path):
    try:
        return time.time() - path.stat().st_mtime
    except OSError:
        return 1e9


# ---------------------------------------------------------------- Pi runs

def task_doing(task_dir):
    """What the Pi agent in this task is doing now: a command still running (the engine sits idle meanwhile) or the model."""
    ev = task_dir / "events.jsonl"
    if not ev.is_file():
        return None
    with ev.open("rb") as f:
        f.seek(max(0, ev.stat().st_size - 400_000))
        lines = f.read().decode("utf-8", errors="replace").splitlines()[1:]
    running = {}
    for line in lines:
        try:
            e = json.loads(line)
        except ValueError:
            continue
        t = e.get("type")
        if t == "tool_execution_start":
            running[e.get("toolCallId")] = (e.get("toolName"), (e.get("args") or {}).get("command") or json.dumps(e.get("args"))[:200])
        elif t == "tool_execution_end":
            running.pop(e.get("toolCallId"), None)
    if running:
        name, cmd = list(running.values())[-1]
        return {"kind": "tool", "tool": name, "command": str(cmd)[:240], "for_s": round(age(ev))}
    return {"kind": "model", "for_s": round(age(ev))}


def pi_runs():
    """Each engine seen in a run log changed in the last 2 days: progress, passes by kind, ETA."""
    out = []
    for log in BENCH.glob("*/*.log"):
        if age(log) > 2 * 86400:
            continue
        text = log.read_text(encoding="utf-8", errors="replace")
        rows = {}
        for line in text.splitlines():
            m = LINE.match(line)
            if m:
                rows.setdefault(m["engine"], []).append(m)
        for engine, ms in rows.items():
            runs = log.parent / "runs" / engine
            dirs = sorted((d for d in runs.iterdir() if d.is_dir()), key=lambda d: d.stat().st_ctime) if runs.is_dir() else []
            started = dirs[0].stat().st_ctime if dirs else None
            current = dirs[-1].name if dirs and len(dirs) > len(ms) else None
            by = {k: [0, 0] for k in PI_TASKS}
            for m in ms:
                by[kind(m["task"])][1] += 1
                by[kind(m["task"])][0] += m["result"] == "PASS"
            done = len(ms)
            # Running if the log or the newest task folder changed within the 30-minute task limit (+5): a task can sit
            # silent for most of that while the model runs its own test script.
            newest = min([age(log)] + ([age(dirs[-1])] + [age(p) for p in dirs[-1].iterdir()] if dirs else []))
            active = newest < 35 * 60 and done < sum(PI_TASKS.values())
            ended = time.time() if active else log.stat().st_mtime
            elapsed = (ended - started) if started else None
            current_for = (time.time() - dirs[-1].stat().st_ctime) if current else None
            eta = elapsed / done * (sum(PI_TASKS.values()) - done) if active and elapsed and done else None
            out.append({
                "engine": engine, "log": str(log.relative_to(LAB)), "done": done, "total": sum(PI_TASKS.values()),
                "passed": sum(m["result"] == "PASS" for m in ms), "by_kind": by, "active": active,
                "elapsed_min": round(elapsed / 60, 1) if elapsed else None, "eta_min": round(eta / 60) if eta else None,
                "doing": safe(lambda: task_doing(dirs[-1]), None) if active and current else None,
                "current": current if active else None, "current_min": round(current_for / 60, 1) if active and current_for else None,
                "fails": [f"{m['task']}#{m['sample']}" for m in ms if m["result"] != "PASS"],
                "last": [{"task": f"{m['task']}#{m['sample']}", "result": m["result"], "s": int(m["s"]), "out": int(m["out"])} for m in ms[-6:]][::-1],
                "updated_s": round(age(log)),
            })
    return sorted((r for r in out if r["active"]), key=lambda r: r["updated_s"])


def sweeps():
    """The speed test running now: its folder's engines.jsonl rows so far, and the case whose server log is being written."""
    out = []
    folders = {p.parent.parent for p in BENCH.glob("*/logs/*.log") if age(p) < 120}
    for folder in folders:
        logs = list((folder / "logs").glob("*.log"))
        newest = min(logs, key=age)
        case = newest.name.removesuffix(".engine.log").removesuffix(".log")
        f = folder / "engines.jsonl"
        rows = []
        if f.exists():
            for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if isinstance(r, dict) and "case" in r and age(f) < 6 * 3600:
                    rows.append(r)
        if case not in {r["case"] for r in rows}:
            rows.append({"case": case, "running": True, "since_s": round(time.time() - newest.stat().st_ctime)})
        out.append({"folder": folder.name, "rows": [shape(r) for r in rows[-10:]]})
    return out


def shape(r):
    return {"case": r.get("case"), "running": r.get("running", False), "since_s": r.get("since_s"), "load_s": r.get("load_s"),
            "decode": r.get("decode"), "median": r.get("decode_median"), "read_short": (r.get("read9k") or {}).get("tps"),
            "read_long": (r.get("read33k") or {}).get("tps"), "vram": r.get("vram_mib"), "error": r.get("error")}


# ---------------------------------------------------------------- the engine working now

_slots = {}


def llama_live():
    """llama.cpp logs nothing while it writes, so ask the servers: /slots has tokens written and prompt tokens read so
    far; the change since the last poll gives the live speed. 8080 is the launcher and Pi; 1808x the benchmark sweeps."""
    import urllib.request
    now = time.time()
    for port in (8080, 18084, 18083, 18085, 18080, 18081, 18082):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/slots", timeout=0.4) as r:
                slots = json.loads(r.read())
        except Exception:
            continue
        if not isinstance(slots, list):
            continue
        for s in slots:
            if not s.get("is_processing"):
                continue
            dec = (s.get("next_token") or [{}])[0].get("n_decoded", 0)
            read = s.get("n_prompt_tokens_processed", 0)
            key = (port, s.get("id"), s.get("id_task"))
            prev = _slots.get(key)
            _slots[key] = (now, dec, read)
            if not prev or now <= prev[0]:
                return {"phase": "writing" if dec else "reading the prompt", "tokens": dec or read, "tps": None, "port": port}
            dt = now - prev[0]
            if dec > prev[1]:
                return {"phase": "writing", "tokens": dec, "tps": round((dec - prev[1]) / dt, 1), "port": port}
            if read > prev[2]:
                return {"phase": "reading the prompt", "tokens": read, "tps": round((read - prev[2]) / dt), "port": port}
            return {"phase": "writing" if dec else "reading the prompt", "tokens": dec or read, "tps": None, "port": port}
    return None


LLAMA_EVAL = re.compile(r"^\s*eval time =\s+([\d.]+) ms /\s+(\d+) tokens.*?([\d.]+) tokens per second", re.M)


def live_engine():
    """The newest engine log: Strata's *.engine.log / engine.log, or a llama-server log (benchmarks\\*\\logs\\*.log)."""
    logs = [p for p in BENCH.glob("**/*engine.log") if age(p) < 2400]     # llama.cpp is silent between replies
    logs += [p for p in BENCH.glob("*/logs/*.log") if age(p) < 600]
    if LAUNCHER_RUNS.is_dir():
        logs += [p for p in LAUNCHER_RUNS.glob("*/engine.log") if age(p) < 2400]
        logs += [p for p in LAUNCHER_RUNS.glob("*/server.log") if age(p) < 2400]
    slot = llama_live()
    if not logs:
        return {"log": f"llama-server on port {slot['port']}", "updated_s": 0, "live": slot, "recent": [], "long_tps": None,
                "hit": None, "fallback": False} if slot else None
    log = min(logs, key=age)
    text = tail(log)
    lines = text.splitlines()
    live = None
    for l in (reversed(lines[-40:]) if age(log) < 20 else []):     # Strata's progress lines, only while it is writing them
        m = LIVE.search(l)
        if m:
            live = {"phase": m[1].split(":")[0], "tokens": int(m[2].replace(",", "")), "tps": float(m[3])}
            break
    done = [(int(a.replace(",", "")), int(b), float(c)) for a, b, c in DONE.findall(text)]
    # llama.cpp prints one "eval time = X ms / N tokens (..., Y tokens per second)" per reply (and "prompt eval" for reading)
    done += [(int(n), round(float(ms) / 1000), float(tps)) for ms, n, tps in LLAMA_EVAL.findall(text)]
    if slot:
        live = slot
    long = [n / s for n, s, _ in done if n >= 2000 and s]
    hits = [float(h) for h in HIT.findall(text)][-20:]
    try:
        where = str(log.relative_to(LAB))
    except ValueError:
        where = str(log)
    return {"log": where, "updated_s": round(age(log)), "live": live,
            "recent": [{"tokens": n, "s": s, "tps": t} for n, s, t in done[-8:]][::-1],
            "long_tps": round(sum(long[-10:]) / len(long[-10:])) if long else None,
            "hit": round(sum(hits) / len(hits), 1) if hits else None,
            "fallback": "not enough RAM for the expert arena" in text or "reads the experts from the file" in text}


# ---------------------------------------------------------------- hardware, processes, downloads

class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong), ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong), ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong), ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]


def hardware():
    m = MEMORYSTATUSEX()
    m.dwLength = ctypes.sizeof(m)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    hw = {"ram_total_gb": round(m.ullTotalPhys / 2**30, 1), "ram_free_gb": round(m.ullAvailPhys / 2**30, 1)}
    try:
        q = subprocess.run(["nvidia-smi", "--query-gpu=name,utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw,clocks.sm",
                            "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=5).stdout.strip().split(", ")
        hw.update(gpu=q[0], gpu_util=int(q[1]), vram_used=int(q[2]), vram_total=int(q[3]), temp=int(q[4]),
                  power=float(q[5]), clock=int(q[6]))
    except Exception:
        pass
    procs = []
    try:
        for row in subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True, timeout=5).stdout.splitlines():
            cells = [c.strip('"') for c in row.split('","')]
            if len(cells) >= 5 and re.match(r"(strata.*|llama-server|InferenceLab)\.exe$", cells[0], re.I):
                procs.append({"name": cells[0], "pid": cells[1], "mem_gb": round(int(re.sub(r"\D", "", cells[4]) or 0) / 2**20, 1)})
    except Exception:
        pass
    hw["processes"] = procs
    return hw


_sizes = {}


def downloads():
    out = []
    now = time.time()
    for root in (LAB / "downloads", LAB / "models"):
        for p in root.rglob("*"):
            try:
                st = p.stat()
            except OSError:
                continue
            if not p.is_file() or now - st.st_mtime > 120 or st.st_size < 50 * 2**20:
                continue
            prev = _sizes.get(p)
            rate = (st.st_size - prev[1]) / (now - prev[0]) if prev and now > prev[0] else None
            _sizes[p] = (now, st.st_size)
            out.append({"file": str(p.relative_to(LAB)), "gb": round(st.st_size / 1e9, 2),
                        "mb_s": round(rate / 1e6, 1) if rate else None})
    return out


# ---------------------------------------------------------------- server

_cache = {"t": 0, "data": None}
_lock = threading.Lock()


def safe(fn, empty):
    """One section failing (an odd file) must not blank the whole page."""
    try:
        return fn()
    except Exception as error:
        print(f"{fn.__name__}: {error!r}", flush=True)
        return empty


def state():
    with _lock:
        if time.time() - _cache["t"] > 3:
            _cache["data"] = {"time": time.strftime("%H:%M:%S"), "pi": safe(pi_runs, []), "sweeps": safe(sweeps, []), "engine": safe(live_engine, None),
                              "hw": safe(hardware, {"processes": []}), "downloads": safe(downloads, [])}
            _cache["t"] = time.time()
        return _cache["data"]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/api/state"):
            body, ctype = json.dumps(LIVE_CODE.get("state", state)()).encode(), "application/json"
        elif self.path in ("/", "/index.html"):
            body, ctype = (Path(__file__).parent / "index.html").read_bytes(), "text/html; charset=utf-8"
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


LIVE_CODE = {}


def reload_on_change():
    """Reload this file's code inside the running server when it changes, so a copy left running (in a terminal, say)
    picks up fixes without a restart. index.html is read per request anyway."""
    import runpy
    me = Path(__file__)
    seen = me.stat().st_mtime
    while True:
        time.sleep(2)
        try:
            mtime = me.stat().st_mtime
            if mtime != seen:
                seen = mtime
                LIVE_CODE["state"] = runpy.run_path(str(me), run_name="dashboard_reloaded")["state"]
                print(time.strftime("%H:%M:%S"), "dashboard.py changed: code reloaded", flush=True)
        except Exception as error:                  # a half-saved or broken file: keep the code that works
            print(time.strftime("%H:%M:%S"), f"reload failed, keeping the running code: {error!r}", flush=True)


if __name__ == "__main__":
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        sys.exit(f"Port {PORT} is in use: the dashboard is probably already running (or pass --port N).")
    print(f"InferenceLab dashboard on http://127.0.0.1:{PORT}", flush=True)
    threading.Thread(target=reload_on_change, daemon=True).start()
    server.serve_forever()
