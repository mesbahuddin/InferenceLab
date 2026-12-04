# Qwen4-35B-A3B in the lab (2026-12-04, phase 1)

Qwen4-35B-A3B: 35B parameters with 3B active (256 experts, 8 routed + 1 shared), a 20B n-gram "engram" table and a
built-in MTP head. 40 layers (3 Gated DeltaNet then 1 sparse attention, repeated), so only 10 layers keep a KV cache.
Effort levels: xhigh / high (template default) / low / off.

Machine: Office, RTX 4070 Ti SUPER 16 GB, i9-14900KF, 32 GB DDR5. The Home 3060 preset uses the same settings and
has not been measured.

## Files

| What | Where | SHA-256 |
|---|---|---|
| Unsloth llama.cpp b12966-mix-e49c75f (cuda13 portable) | `engines\unsloth-b12966-mix-e49c75f` | zip 190c1b2e… |
| Mainline llama.cpp b12977 (CUDA 13.5) + cudart | `engines\llama-b12977-cuda13.5` | 9498ee96… / c2bf4cc2… |
| UD-IQ4_XS model + MTP (part 1, 20.5 GB) | `models\qwen4\UD-IQ4_XS\…-00001-of-00002.gguf` | 513d029c… |
| Engram IQ4_NL (part 2, 11.5 GB), shared by both quants | `…-00002-of-00002.gguf` (hard link in UD-Q4_K_XL) | 419b9385… |
| UD-Q4_K_XL part 1 (24.7 GB) | `models\qwen4\UD-Q4_K_XL\…-00001-of-00002.gguf` | c70ce391… |
| Vision projector | `models\qwen4\mmproj-BF16.gguf` | db3ccef7… |

Unsloth repo revision 85a51187d937d87d799be9a10fa30732ee31432c. `download.ps1` re-runs resumably; `fetch.py`
downloads 64 MiB ranges over 8 connections, because Hugging Face throttles one connection to about 1.3 MB/s.

## Speed sweep (`run_qwen4.py`, results.jsonl, sweep-*.txt)

Workloads: prose, code and a ~39K-token code-context prompt, 800 output tokens each at temperature 1.0, 64K context,
fit with a 768 MiB margin, flash attention, f16 KV, one slot. Decode tok/s for prose / code / long, then long-prompt
reading tok/s.

| Engine | Quant | Case | Decode | Reading |
|---|---|---|---|---|
| Unsloth | IQ4_XS | plain | 64.7 / 63.4 / 66.9 | 828 |
| **Unsloth** | **IQ4_XS** | **`--moe-cache-mib auto`** | **91.6 / 89.8 / 90.3** | 783 |
| Unsloth | IQ4_XS | moe, 128K | 84.3 / 86.6 / 92.3 | 672 |
| Unsloth | IQ4_XS | moe + MTP 1 (~72% accepted) | 82.1 / 83.5 / 87.2 | 572 |
| Unsloth | IQ4_XS | moe + MTP 1, 128K | 80.6 / 80.9 / 80.9 | 605 |
| Unsloth | IQ4_XS | MTP 2 (~47% accepted) | 72–75 | |
| Unsloth | IQ4_XS | moe + MTP 2 | 75–86 | |
| Unsloth | IQ4_XS | moe + mmproj on GPU / CPU | 88 / 88 / 95 · 92 / 87 / 89 | |
| Unsloth | Q4_K_XL | plain | 56.5 / 54.7 / 60.4 | 621 |
| Unsloth | Q4_K_XL | moe + MTP 1 | 60.9 / 53.4 / 71.5 | 450 |
| Mainline | IQ4_XS | plain | 75.1 / 75.9 / 74.4 | **1,087** |
| Mainline | IQ4_XS | MTP 1 | 81 / 84 / 80 | 899 |
| Mainline | IQ4_XS | `--moe-cache-mib 9984` | 81 / 81 / 84 | |
| Mainline | IQ4_XS | moe 9984 + MTP 1 | 53–59 | |

Also tried and worse: q8_0 KV (no gain), `--lazy-mode off` (engram fully in RAM: 32–68), `--moe-cache-cpu-share`
0.25 and 0.5, and Unsloth's own `-ot per_layer_token_embd=CPU` (13 tok/s: any `-ot` makes `--fit` abort, so the
model overflowed VRAM). Mainline does not accept `--moe-cache-mib auto`, only a number.

**Winner, used by the launcher profile:** Unsloth b12966, UD-IQ4_XS, `--moe-cache-mib auto`, no MTP, f16 KV,
fit-target 768, mmproj-BF16 on the GPU: about 90 tok/s, short of Unsloth's quoted 127 (a 24 GB card). MTP pays off
only without the MoE cache. Mainline reads long prompts about 40% faster but decodes about 17% slower.

Not tried: vLLM, SGLang (the DFlash2 drafter RadixArk/Qwen4-35B-A3B-Dflash2 needs it), TokenSpeed. Strata and NInfer
have Qwen4 support only in open pull requests.

## Launcher

Profile `qwen4-35b` "Qwen4 35B-A3B · IQ4_XS", model id `qwen4-35b-a3b`, tuning `qwen4` in systems.json (quant,
fitTarget, kvType64k/128k, moeCacheMib, mtpDraft, mmproj, extraArgs). Thinking: Default = the template's high;
Off = `--reasoning off` with the non-thinking sampling (0.7 / 0.8 / 20 / 0, presence penalty 1.5); Low = low;
Medium = high; High = xhigh; no Max. Thinking sampling 1.0 / 0.95 / 20 / 0. Browser chat and a llama-server engine
card in the Monitor. Pi: `qwen4-35b-a3b` in both InferenceLab providers, with images, Pi levels minimal/low → low,
medium → high, high → xhigh.

## Through the launcher (`test-launcher.ps1`, `run_compare.py`, compare.txt, compare.jsonl, answers\)

Each model started from the launcher (Office preset, 64K, Default thinking), with Pi's "medium" request settings
(16,384-token thinking budget, 32,768 output tokens; Qwen4 gets `reasoning_effort` "high", which is what Pi's
medium maps to). One run each.

| Model | Load | LRU cache: time, output (thinking / answer), tok/s | Bug fix: time, output, tok/s |
|---|---|---|---|
| Qwen4 35B-A3B IQ4_XS | 16 s | 249.6 s, 21,723 (14,775 / 6,946), **87.8** | 13.0 s, 1,016 (702 / 312), **83.2** |
| Caveling 2 Mini Q4 (DSpark 3) | 17 s | 31.7 s, 2,528 (982 / 1,539), 83.8 | 12.4 s, 804 (644 / 153), 67.8 |
| Gyro-S (Strata + DFlash2) | 29 s | 53.3 s, 2,749, 52.9 | 19.0 s, 976, 62.2 |

Qwen4 decodes fastest per token, but on the open-ended LRU task it thought for almost the whole 16K budget and wrote
a 7K-token answer, so it took 8× Caveling's time. On the short bug fix it matched Caveling. Answers are in
`answers\`.

A request with `reasoning_effort` "medium" gets HTTP 400 from Qwen4's template (first run, compare.txt); Pi is not
affected because its map sends low/high/xhigh.
