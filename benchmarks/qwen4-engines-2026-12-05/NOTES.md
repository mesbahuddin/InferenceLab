# Qwen4 35B-A3B on three engines (2026-12-05, RTX 4070 Ti SUPER 16 GB, i9-14900KF, 32 GB DDR5)

Engines:
- **Unsloth llama.cpp b12966** (the launcher's): UD-IQ4_XS, `--moe-cache-mib auto`, f16 KV.
- **llama.cpp b13004** (mainline, 2026-12-05, `engines\llama-b13004-cuda13.5`): UD-IQ4_XS, a fixed `--moe-cache-mib`
  (mainline has no `auto`), f16 KV; MTP depth 1 from the file's own MTP layer.
- **Strata 0.2.26, engine 0.1.74** (`engines\strata-q4-lite-0.1.74-cuda13`), run outside the Strata app through its
  own server (`serve/server.py` from the v0.2.26 source on the app's bundled Python):
  - our UD-IQ4_XS on its `strata.exe` (qwen4exp) engine, prepared by `strata_prep.py` with Strata's own tools
    (`models\qwen4\strata`: 19 GB trunk view, 0.8 GB pack, tokenizer, uniform expert profile). Strata's default
    `--spec 2` lookup drafting. MTP: the draft layer built from blk.40 of our own shard 1 (`tools/qwen4_mtp_rt.py`,
    IQ4_NL as stored, 0.5 GB), `--spec 3 --spec-min-p 0.5`. Loop: `Qwen4-35B-A3B-Loop.safetensors`, 2 passes.
  - Strata's Balanced `.strata` pack (22.6 GB + 11.5 GB PLE table) on `strata-q4-lite.exe`.

`engines_sweep.py` measures every engine the same way from the client, streaming: a 256-token warm-up, three
1,024-token generations (decode tok/s between the first and last token; usage counts checked against the stream),
then ~9K- and ~30K-token prompts with a unique first line (prompt tok/s from the time to the first token, thinking
off). Results: `engines.jsonl`, logs and one saved answer per case in `logs\`. Empty context in every case.

| Case | Decode tok/s (median of 3) | Read 9K tok/s | Read 30K tok/s | Warm-up tok/s |
|---|---|---|---|---|
| Unsloth, 64K (launcher) | 84.9 / again 86.7 | 456 / 556 | 655 / 633 | 26 / 59 |
| Unsloth, 128K | 76.6 | 430 | 567 | 30 |
| Unsloth, 256K | 64.3 | 381 | 506 | 25 |
| Mainline b13004, 64K, cache 8704 | 74.8 | 441 | 638 | 21 |
| Mainline, 64K, cache 8192 + MTP 1 | 73.3 | 435 | 586 | 25 |
| Mainline, 64K, no cache | 71.6 | 740 | 853 | 50 |
| Mainline, 128K | 75.6 | 422 | 589 | 32 |
| Mainline, 256K | 57.1 | 389 | 505 | 27 |
| Strata IQ4_XS, int8 KV, 64K | 151.3 | 3,015 | 4,026 | 129 |
| Strata IQ4_XS, fp16 KV, 64K | 152.1 | 2,635 | 3,324 | 130 |
| Strata IQ4_XS, int8, 128K | 150.4 | 3,008 | 4,041 | 126 |
| Strata IQ4_XS, int8, 256K | 145.5 | 3,058 | 3,914 | 123 |
| **Strata IQ4_XS, int8, MTP, 64K** | **190.9** | **3,121** | **4,071** | 185 |
| Strata IQ4_XS, int8, MTP, 128K | 179.8 | 3,079 | 4,009 | 163 |
| Strata IQ4_XS, int8, MTP, 256K | 177.5 | 2,957 | 3,912 | 164 |
| Strata IQ4_XS, int8, Loop, 64K | 93.9 | (3,152) | (4,038) | 80 |
| Strata Balanced, 64K | 38.5 | 292 | 274 | 38 |
| Strata Balanced, MTP, 64K (smoke run) | 25.1 | 117 | 114 | 26 |

- **Strata on our own IQ4_XS is 1.8x faster at decoding and 5-6x faster at reading prompts** than the launcher's
  engine, and **2.2x faster with MTP** (191 against 85 tok/s). It also needs no warm-up (full speed on the first
  request) and loses little with context size (178 tok/s at 256K with MTP, against 64 for Unsloth).
- **Mainline b13004 is slower than Unsloth** (75 against 85 tok/s at 64K); MTP still gives nothing on llama.cpp.
- **Loop** costs 38% of decode speed (94 against 151 tok/s). Its prompt figures are not Loop's: the read requests
  run with thinking off, and Strata bypasses the Loop when thinking is off.
- **Balanced does not fit a 16 GB card**: 18.2 GB of experts, 7.3 GB of them in pinned host memory read over PCIe.
  It is Strata's build for 24 GB cards.
- Not tested yet: answer quality on Strata (the 118-task suite), long filled contexts on Strata, and whether Loop
  improves answers.
