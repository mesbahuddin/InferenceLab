# Qwen4-35B-A3B in the lab (2026-12-04, phase 1)

Qwen4-35B-A3B: 35B parameters with 3B active (256 experts, 8 routed + 1 shared), a 20B n-gram "engram" table and a
built-in MTP head. 40 layers (3 Gated DeltaNet then 1 sparse attention, repeated), so only 10 layers keep a KV cache.
Effort levels: xhigh / high (template default) / low / off.

Machine: RTX 4070 Ti SUPER 16 GB, i9-14900KF, 32 GB DDR5. The RTX 3060 preset uses the same settings and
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

Each model started from the launcher (RTX 4070 Ti SUPER preset, 64K, Default thinking), with Pi's "medium" request settings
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


## Cold start and the launcher's warm-up (`warmup_test.py`, warmup.txt, `test-warmup-launcher.ps1`, warmup-launcher.txt)

A launcher run from Pi on 2026-12-04 (14:41) showed the first request after load reading its 496-token prompt at
26 tok/s (18.8 s to the first token) and decoding from ~30 tok/s up to ~85 over 30 s, while the engine's RAM grew
from 3.6 to 19 GB. The next request ran at full speed. The sweep scripts never saw this because they send a warm-up
request before timing.

`warmup_test.py` empties the file cache (reads the 58 GB Gyro-S file), starts the engine with the launcher's
arguments, runs a warm-up, then a real ~330-token request with 1,500 output tokens:

| Warm-up | Warm-up time | Real request | Prompt reading | Decode (first 3 s windows) |
|---|---|---|---|---|
| none | – | 36.8 s | 27 tok/s | 61.8 (35, 46, 62…) |
| "Say hi.", 16 tokens | 4.2 s | 37.9 s | 37 | 51.4 (43, 41, 71…) |
| 1.8K-token code prompt, 64 tokens | 31.5 s | 22.6 s | 222 | 71.0 (39, 62, 69…) |
| 1.8K-token code prompt, 512 tokens | 35.1 s | 18.4 s | 318 | 86.3 (80, 81, 86…) |
| read part 1 into the file cache first | 14.7 s | 31.9 s | 44 | 61.7 (33, 47, 65…) |
| read both parts first | 21.1 s | 30.8 s | 38 | 68.1 (39, 49, 76…) |
| part 1 + "Say hi." | 19.2 s | 31.9 s | 40 | 62.9 (44, 41, 74…) |
| short prompt, 512 tokens | 21.0 s | 22.4 s | 98 | 78.7 (68, 72, 80…) |
| **short prompt, 256 tokens** (3 runs) | **7.4–8.8 s** | **17.8–20.8 s** | 170–342 | **79.0–88.7** (74–82 from the start) |

Pre-reading the files barely helped, so the cost isn't the SSD: the engine sets each expert up the first time it is
used. Generating does that; a short prompt with a 256-token answer did it in about 8 s, and load + warm-up + the
first request took ~45 s instead of ~54 s. (The 512-token runs were no better; run-to-run spread is a few tok/s.)

The launcher now sends that request (a CSV-parser prompt, `warmUpTokens` 256 in the `qwen4` block of systems.json,
0 turns it off) straight to the engine port after load, shows "Warming up…", and only then reports Running; it is not
listed as a request in the Monitor. Through the launcher from a cold cache (warmup-launcher.txt): loaded at 17.3 s,
Running at 27.0 s, then the first request took 21.0 s with the prompt read at 142 tok/s and decode at 80.1 tok/s.
