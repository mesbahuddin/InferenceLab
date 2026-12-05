"""Qwen4 35B-A3B long-context test: can it find eight engineering facts spread through a ~120K or ~240K-token context,
and does an 8-bit KV cache (q8_0, half the memory of f16) make it worse? The answer decides the 128K/256K defaults,
above all for the 12 GB RTX 3060, which needs the smaller cache to fit 256K.

The filler is LiveCodeBench problem statements plus InferenceLab's own source and notes, cut to an exact token count
with the engine's /tokenize. Eight facts ("needles") go in at depths from 5% to 95%, in a different order for each
repeat; two decoys carry near-miss values. The model answers eight questions as JSON; each answer must contain its
key values. One request per case, Default thinking.

Usage: python -I longctx.py [case ...]   cases: f16-120k, q8-120k, f16-240k, q8-240k (default: all, 3 repeats each)
"""
import json
import random
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB = HERE.parent.parent
EXE = LAB / "engines/unsloth-b12966-mix-e49c75f/llama-server.exe"
Q = LAB / "models/qwen4"
LCB = LAB / "datasets/livecodebench/test6.jsonl"
PORT = 18083
URL = f"http://127.0.0.1:{PORT}"
REPEATS = 3

CASES = {"f16-120k": ("f16", 131072, 120000), "q8-120k": ("q8_0", 131072, 120000),
         "f16-240k": ("f16", 262144, 240000), "q8-240k": ("q8_0", 262144, 240000)}

NEEDLES = [
    "Design note 14: on board revision C the TMP117 temperature sensor sits on bus I2C3 at address 0x4A.",
    "Production note: the PCG-7 bootloader occupies flash sectors 0 and 1, so the application is linked at 0x08008000.",
    "Field report 221: firmware 3.4.1 lost UART sync above 921600 baud, so firmware 3.4.2 lowered the default to 460800 baud.",
    "Mechanical note: the enclosure lid uses four M2.5 x 6 mm screws, and the gasket groove is 1.8 mm deep.",
    "Layout note: the USB differential pair on the PCG-7 board is routed at 90 ohm with 0.18 mm tracks and a 0.15 mm gap.",
    "Test note: the burn-in fixture runs at 65 C for 48 hours and logs every 10 minutes.",
    "Supplier note: the 12 V input connector is a Wurth 691137710002, and the approved alternate is a Phoenix 1935161.",
    "Power note: the 3V3_ANA rail uses a TPS7A2033 LDO, which must not supply more than 120 mA.",
]
DECOYS = [
    "Archive note: on board revision B the TMP117 temperature sensor was on bus I2C1 at address 0x48.",
    "Old release note: firmware 3.3 used 921600 baud as its default.",
]
QUESTIONS = [
    ("tmp117_rev_c", "On board revision C, which I2C bus and address is the TMP117 on?", ["I2C3", "0x4A"]),
    ("app_link_address", "At what flash address is the PCG-7 application linked?", ["0x08008000"]),
    ("baud_3_4_2", "What is the default UART baud rate in firmware 3.4.2?", ["460800"]),
    ("gasket_depth", "How deep is the enclosure's gasket groove, in mm?", ["1.8"]),
    ("usb_pair", "What track width and gap is the USB differential pair routed with, in mm?", ["0.18", "0.15"]),
    ("burn_in", "What temperature and how many hours does burn-in run?", ["65", "48"]),
    ("alt_connector", "What is the approved alternate 12 V input connector part?", ["1935161"]),
    ("ana_ldo", "Which LDO feeds 3V3_ANA and what is its current limit in mA?", ["TPS7A2033", "120"]),
]


def post(path, body, timeout=3600):
    req = urllib.request.Request(URL + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def filler_pieces():
    pieces = []
    with open(LCB, encoding="utf-8") as f:
        for line in f:
            p = json.loads(line)
            pieces.append(f"Problem {p['question_title']}\n\n{p['question_content']}")
    for pattern in ("runscript/InferenceLab.Gui/*.cs", "benchmarks/*/*.py", "benchmarks/*/NOTES.md"):
        for path in sorted(LAB.glob(pattern)):
            if "longctx" not in str(path):
                pieces.append(f"File {path.name}\n\n{path.read_text(encoding='utf-8', errors='replace')}")
    return pieces


def build(target, rng):
    pieces = filler_pieces()
    rng.shuffle(pieces)
    # Estimate with ~3.5 characters per token, then trim to the exact count with /tokenize.
    text, i = "", 0
    while len(text) < target * 3.7:
        text += pieces[i % len(pieces)] + "\n\n"
        i += 1
    tokens = post("/tokenize", {"content": text})["tokens"]
    while len(tokens) > target:
        text = text[: int(len(text) * target / len(tokens) * 0.999)]
        tokens = post("/tokenize", {"content": text})["tokens"]
    paragraphs = text.split("\n\n")
    facts = NEEDLES[:]
    rng.shuffle(facts)
    depths = [0.05 + 0.9 * k / (len(facts) - 1) for k in range(len(facts))]
    inserts = sorted(zip(depths, facts)) + [(rng.uniform(0.1, 0.9), d) for d in DECOYS]
    for depth, fact in sorted(inserts, reverse=True):
        paragraphs.insert(int(len(paragraphs) * depth), fact)
    return "\n\n".join(paragraphs), len(tokens)


def grade(answer):
    m = re.findall(r"\{[\s\S]*\}", answer)
    try:
        data = json.loads(m[-1]) if m else {}
    except json.JSONDecodeError:
        data = {}
    flat = {k: json.dumps(v) if not isinstance(v, str) else v for k, v in data.items()} if isinstance(data, dict) else {}
    result = {}
    for key, _, need in QUESTIONS:
        value = flat.get(key, "")
        result[key] = all(n.lower() in value.lower() for n in need)
    return result


def run(case):
    kv, ctx, target = CASES[case]
    args = [str(EXE), "--model", str(Q / "UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf"),
            "--mmproj", str(Q / "mmproj-BF16.gguf"), "--alias", "qwen4-35b-a3b", "--ctx-size", str(ctx), "--parallel", "1",
            "--fit", "on", "--fit-target", "768", "--moe-cache-mib", "auto", "--flash-attn", "on",
            "--cache-type-k", kv, "--cache-type-v", kv, "--cache-ram", "0", "--jinja",
            "--temp", "1.0", "--top-p", "0.95", "--top-k", "20", "--min-p", "0", "--spec-type", "none",
            "--no-reasoning-preserve", "--host", "127.0.0.1", "--port", str(PORT)]
    log = open(HERE / f"{case}.log", "w", encoding="utf-8")
    proc = subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT, cwd=EXE.parent,
                            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    try:
        start = time.perf_counter()
        while True:
            if proc.poll() is not None:
                raise RuntimeError(f"engine exited with {proc.returncode}")
            try:
                urllib.request.urlopen(URL + "/v1/models", timeout=3).read()
                break
            except Exception:
                if time.perf_counter() - start > 600:
                    raise RuntimeError("engine did not start")
                time.sleep(1)
        post("/v1/chat/completions", {"messages": [{"role": "user", "content": "Say hi."}], "max_tokens": 256})
        for rep in range(REPEATS):
            rng = random.Random(f"{case[-4:]}-{rep}")   # the same haystack for f16 and q8 at a given length
            text, n = build(target, rng)
            questions = "\n".join(f'- "{k}": {q}' for k, q, _ in QUESTIONS)
            prompt = ("Below is a large collection of documents. Read it, then answer the questions after it.\n\n"
                      f"<documents>\n{text}\n</documents>\n\nAnswer each question from the documents. Reply with one "
                      f"JSON object whose keys are these names and whose values are short strings:\n{questions}")
            t0 = time.perf_counter()
            row = {"case": case, "kv": kv, "ctx": ctx, "rep": rep, "filler_tokens": n}
            try:
                obj = post("/v1/chat/completions", {"messages": [{"role": "user", "content": prompt}], "max_tokens": 8192,
                                                    "seed": 100 + rep})
                answer = obj["choices"][0]["message"].get("content") or ""
                t = obj.get("timings") or {}
                hits = grade(answer)
                row.update(score=sum(hits.values()), of=len(hits), missed=[k for k, v in hits.items() if not v],
                           prompt_tokens=t.get("prompt_n"), read_tps=round(t.get("prompt_per_second") or 0),
                           decode_tps=round(t.get("predicted_per_second") or 0, 1), finish=obj["choices"][0].get("finish_reason"),
                           wall_s=round(time.perf_counter() - t0), answer=answer[-600:])
            except Exception as error:
                row["error"] = str(error)[:300]
            with open(HERE / "longctx.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps(row) + "\n")
            print(json.dumps({k: v for k, v in row.items() if k != "answer"}), flush=True)
    finally:
        proc.terminate()
        try:
            proc.wait(30)
        except subprocess.TimeoutExpired:
            proc.kill()
        log.close()
        time.sleep(4)


if __name__ == "__main__":
    for c in sys.argv[1:] or list(CASES):
        run(c)
