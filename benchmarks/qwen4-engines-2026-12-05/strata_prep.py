"""Prepares Qwen4-35B-A3B for Strata 0.2.26's engines outside the Strata app, the way its setup.py does
(qwen4_gguf_prepare, qwen4_tokenizer_dir, write_uniform_profile), and writes one run config per test case.

  UD-IQ4_XS GGUF (ours) on the qwen4exp engine (strata.exe):  trunk view, pack, tokenizer, uniform profile
  Balanced .strata on the standalone engine (strata-q4-lite.exe):  tokenizer only

Run with the Python bundled in the Strata app's control folder (it has numpy); the tools come from the Strata source
clone at tag v0.2.26 (downloads\\strata-0.2.26\\src).

Usage: <strata python> strata_prep.py prep          # one time: trunk view (~20 GB), pack, tokenizer, profile
       <strata python> strata_prep.py configs       # writes configs\\<case>.json
"""
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB = HERE.parent.parent
# the Strata v0.2.26 source's terminal folder: the launcher's copy in engines, else the clone in downloads
SRC = next((p for p in (LAB / "engines" / "strata-terminal-0.2.26", LAB / "downloads" / "strata-0.2.26" / "src" / "terminal")
            if (p / "serve" / "server.py").is_file()), LAB / "engines" / "strata-terminal-0.2.26")
ENGINE = LAB / "engines" / "strata-q4-lite-0.1.74-cuda13"
Q = LAB / "models" / "qwen4"
OUT = Q / "strata"                                  # everything prepared goes here
HF = LAB / "downloads" / "strata-qwen4-hf"          # the Balanced pack, its PLE table and the Loop file
SHARD1 = Q / "UD-IQ4_XS" / "Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf"
SHARD2 = Q / "UD-IQ4_XS" / "Qwen4-35B-A3B-UD-IQ4_XS-00002-of-00002.gguf"
TRUNK = OUT / "trunk40-UD-IQ4_XS.gguf"
PACK = OUT / "pack-UD-IQ4_XS"
TOKDIR = OUT / "tokenizer"                          # extract_hf writes OUT/tokenizer from OUT/tokenizer-hf
PROFILE = OUT / "expert-profile-40x256.bin"
LOOP = HF / "Qwen4-35B-A3B-Loop.safetensors"
MTP_GGUF = OUT / "mtp-rt-UD-IQ4_XS"                # the draft layer: blk.40 of our shard 1 (tools/qwen4_mtp_rt.py, IQ4_NL as stored)
MTP_STRATA = HF / "Qwen4-35B-A3B-MTP.strata"
sys.path[:0] = [str(SRC), str(SRC / "tools")]


def run(cmd):
    print(">", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], check=True, cwd=SRC)


def prep():
    from strata_control import qwen4_family as F
    import strata_tokenizer
    OUT.mkdir(parents=True, exist_ok=True)
    if not TRUNK.is_file():
        run([sys.executable, SRC / "tools" / "qwen4_split_gguf.py", "--gguf", SHARD1, "--out", TRUNK])
    if not (PACK / "native_experts.txt").exists():
        run([sys.executable, SRC / "tools" / "iq_pack.py", "--gguf", TRUNK, "--out", PACK, "--compat-bf16"])
    if not (TOKDIR / "vocab.json").is_file():
        strata_tokenizer.extract_hf(OUT / "tokenizer-hf", OUT, pre=F.TOKENIZER_PRE)
    if not PROFILE.is_file():
        F.write_uniform_profile(PROFILE)
    if not (MTP_GGUF / "dense.bin").is_file():
        run([sys.executable, SRC / "tools" / "qwen4_mtp_rt.py", "--gguf", SHARD1, "--out", MTP_GGUF])
    print("prepared:", TRUNK, PACK, TOKDIR, PROFILE, sep="\n  ")


def configs():
    from strata_control import qwen4_family as F
    (HERE / "configs").mkdir(exist_ok=True)
    gguf = ["--pack", PACK, "--native", TRUNK, "--native-dense-gguf", TRUNK, "--ple-gguf", SHARD2, "--expert-profile", PROFILE,
            *F.GGUF_RUN_ARGS]
    balanced = ["--model", HF / "Qwen4-35B-A3B-Balanced.strata", "--ple-gguf", HF / "Qwen4-35B-A3B-PLE-Q4.gguf"]
    loop_gguf = ["--loop-adapter", LOOP, "--loop-passes", "2", "--loop-coda", "universal"]
    loop_strata = ["--loop-adapter", LOOP, "--loop-passes", "2"]
    cases = {}
    for ctx in (65536, 131072, 262144):
        k = ctx // 1024
        cases[f"strata-gguf-int8-{k}k"] = ("strata.exe", gguf + ["--kv", "int8", *F.GGUF_PLAIN_SPEC, "--max-context", ctx], False)
        cases[f"strata-gguf-fp16-{k}k"] = ("strata.exe", gguf + ["--kv", "fp16", *F.GGUF_PLAIN_SPEC, "--max-context", ctx], False)
        cases[f"strata-balanced-{k}k"] = ("strata-q4-lite.exe", balanced + ["--max-ctx", ctx], False)
    cases["strata-gguf-int8-loop-64k"] = ("strata.exe", gguf + ["--kv", "int8", *loop_gguf, *F.GGUF_PLAIN_SPEC, "--max-context", 65536], True)
    cases["strata-balanced-loop-64k"] = ("strata-q4-lite.exe", balanced + loop_strata + ["--max-ctx", 65536], True)
    cases = {k: (*v, None) for k, v in cases.items()}
    # MTP: the config key; serve turns it into --mtp <file> --spec K (the GGUF build: K 3 with --spec-min-p 0.5; a .strata build: --spec 2)
    for ctx in (65536, 131072, 262144):
        k = ctx // 1024
        cases[f"strata-gguf-int8-mtp-{k}k"] = ("strata.exe", gguf + ["--kv", "int8", *F.GGUF_PLAIN_SPEC, "--max-context", ctx], False, MTP_GGUF)
        cases[f"strata-balanced-mtp-{k}k"] = ("strata-q4-lite.exe", balanced + ["--max-ctx", ctx], False, MTP_STRATA)
    for name, (exe, args, loop, mtp) in cases.items():
        tok = PACK / "tokenizer" if exe == "strata.exe" else TOKDIR      # setup.py: the GGUF build uses the pack's, a .strata build the converted HF files
        cfg = {"exe": str(ENGINE / exe), "args": [str(a) for a in args], "cwd": str(SRC), "tokenizer": str(tok),
               # the build in the model name decides the engine's flag list (the bare family name means Compact, a .strata build)
               "model_name": F.model_key("UD-IQ4_XS" if exe == "strata.exe" else "Balanced"), "arch": F.ARCH, "log": str(HERE / "logs" / f"{name}.engine.log"), "lib_dirs": [],
               "drafting": "off", F.EFFORT_CONFIG_KEY: "high", "thinking": "on"}
        if mtp:
            cfg.update({F.MTP_CONFIG_KEY: str(mtp), F.MTP_MODE_KEY: "on", F.MTP_SPEC_CONFIG_KEY: F.GGUF_SPEC_DEFAULT_K})
        if loop:
            cfg[F.LOOP_CONFIG_KEY] = str(LOOP)
            cfg[F.LOOP_DIRECT_CONFIG_KEY] = True
        (HERE / "configs" / f"{name}.json").write_text(json.dumps(cfg, indent=1), encoding="utf-8")
    print("\n".join(cases))


if __name__ == "__main__":
    {"prep": prep, "configs": configs}[sys.argv[1]]()
