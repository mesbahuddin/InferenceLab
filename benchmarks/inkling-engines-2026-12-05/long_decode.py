"""Writing speed after a long prompt (what a Pi session looks like), per engine layout.
Usage: python -I long_decode.py case ...   (cases from inkling_sweep.py, plus strata-128k-kvcard)"""
import json, random, statistics, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import inkling_sweep as S

S.CASES["strata-128k-kvcard"] = S.strata("strata-128k-kvcard")
TASK = "\n\nNow write a detailed design review of this code: list ten concrete improvements, each with a code sketch."


def one(name):
    log = open(HERE / "logs" / f"long-{name}.log", "w", encoding="utf-8")
    proc = subprocess.Popen(S.CASES[name], stdout=log, stderr=subprocess.STDOUT, cwd=Path(S.CASES[name][0]).parent,
                            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    row = {"case": name}
    try:
        row["load_s"] = S.wait_ready(proc)
        S.stream({"messages": [{"role": "user", "content": "Say hello."}], "max_tokens": 64})
        for label, chars in (("short", 0), ("12k", 40000), ("36k", 120000)):
            text = f"Request {random.randrange(10**9)}.\n\n" + S.READ33[:chars] + TASK
            ttft, dur, n, usage = S.stream({"messages": [{"role": "user", "content": text}], "max_tokens": 600, "seed": 3})
            row[label] = {"prompt": usage.get("prompt_tokens"), "read_s": round(ttft, 1), "tokens": n,
                          "write_tps": round((n - 1) / dur, 1) if dur else None}
            print(name, label, row[label], flush=True)
    except Exception as e:
        row["error"] = str(e)[:300]
    finally:
        S.stop(proc); log.close()
    with open(HERE / "long_decode.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")
    time.sleep(5)


for c in sys.argv[1:]:
    one(c)
