# Monitor window: end-to-end check (2026-12-01, office PC, RTX 4070 Ti SUPER)

`test-monitor.ps1` starts each model at 64K with thinking Default and, through the launcher's pass-through on 8080
(engine on 18181), sends:

- a non-streamed chat request;
- a streamed request;
- a Pi `--print` task that has to call the `write` tool.

It then reads the Monitor window and `requests.jsonl`, unloads the model, and checks both ports. Results are in
`all-engines.txt` (Q4, Q3, Qwen) and `bonsai.txt`. Bonsai's first attempt failed in UI automation, before its
engine started; the rerun passed.

| Check | Inkling Q4 | Inkling Q3 | Qwen Gyro-S | Bonsai 2.5 |
|---|---|---|---|---|
| 8080 while loading | 503 | 503 | 503 | 503 |
| Plain / streamed / Pi tool call | ✓ / ✓ / ✓ | ✓ / ✓ / ✓ | ✓ / ✓ / ✓ | ✓ / ✓ / ✓ |
| Streamed decode, tok/s | 65.8 | 118.7 | 61.7 | 122.3 |
| Pi tool turn decode, tok/s | 79.7 | 105.8 | 84.7 | 147.5 |
| Pi tool turn prompt reading, tok/s | 321 | 2,155 | 454 | 1,526 |
| Draft acceptance (Pi tool turn) | 58% | 25% | 94% | 82% |
| VRAM in use | 15.0 GB | 15.4 GB | 14.5 GB | 12.9 GB |
| Engine RAM (whole job) | 16.2 GB | 12.4 GB | 20.0 GB | 8.5 GB |
| 8080 and 18181 free after unload | ✓ | ✓ | ✓ | ✓ |

- The first request after loading is slow on every engine (warm-up). For example, Qwen's first non-streamed
  request ran at 7.4 tok/s. Judge speed from later requests.
- Browser chat on Q4 (llama-server web UI) was counted correctly: 25 prompt tokens, 80 thinking, 97 answer,
  59 tok/s, the same as the web UI's own counters.
  - The web UI asks for timings on every chunk (`timings_per_token`). The first build kept only the first chunk's
    values, which are all zero. Fixed: the latest timings now win, and a `usage` block wins over them.
- Pi turns re-use the prompt cache: the follow-up turn showed 1,670 of 1,676 prompt tokens cached and a first
  token after 0.16 s.

## Phase 3: Runs view (2026-12-01 15:24)

The installed launcher was rerun on Q4 and Q3 with `test-monitor.ps1 -Only Inkling-2-Mini-UD-Q4_K_XL,Inkling-2-Mini-UD-Q3_K_XL`.

- Both run folders got `run.json` (model, engine, system, 64K, Default, start/ready/stop) and `hardware.csv` (32 and 20 one-second rows).
- The Runs view listed 9 runs with requests (84 older empty runs hidden). Runs from before this build show context, thinking and hardware as "–".
- Comparing Q4 (baseline) with Q3:

| Metric | Q4 | Q3 |
|---|---|---|
| Load time | 16 s | 11 s (−29%) |
| Decode tok/s, median / best | 72.4 / 86.0 | 117.5 (+62%) / 159.1 (+85%) |
| Prompt reading tok/s, median | 401 | 2,105 (+425%) |
| Draft acceptance, median | 44% | 29% |
| Peak VRAM / engine RAM | 15.0 / 17.0 GB | 15.4 / 12.4 GB |
| GPU power under load | 133 W | 184 W |

- **Export runs…** and **Export requests…** wrote `runs-export-q4-vs-q3.csv` (2 rows) and `requests-export-q4-vs-q3.csv` (8 rows) through the save dialog. Their figures match `requests.jsonl`.
- These are 4-request smoke runs, so the medians are rough. Use longer Pi sessions for real comparisons.

## Optional extras: engine card and overlay (2026-12-01 15:50)

`test-extras.ps1` starts each engine at 64K with the Monitor and the overlay open. It reads both while a streamed coding request runs, again after it, and once more after unloading. Full output is in `extras.txt`.

What each engine exposes (probed on its internal port 18181):

- llama-server (Q4, Bonsai): `/slots` only. `/metrics` returns 501 unless started with `--metrics`, and even then neither build has KV metrics: the strings in `llama-server-impl.dll` are only request and token counters. KV in use = the slot's prompt plus generated tokens. After a request this matched the Monitor's "largest context" within one token (Q4 830 vs 831, Bonsai 1,327 vs 1,328).
- NInfer (Q3): `/stats` (experts hits/routes/cpu_routes/transferred_bytes/slots, KV occupancy) and `/metrics` (`ninfer:draft_tokens_total`, `ninfer:draft_accepted_tokens_total`).
- Strata (Qwen): `/metrics` JSON with per-request `hit_rate`, `pcie_share`, `file_mb`, drafts offered/accepted and the expert cache size. `/stats` is 404.

| Engine card after one coding request | Reading |
|---|---|
| Inkling Q4 | KV 830 / 65,536 (1.3%), slot idle, DSpark drafting |
| Inkling Q3 | expert cache hit 98.6% (latest 98.9%), 11.4 GB of experts copied to the GPU, 0.9% routed on CPU, KV 793 / 65,536, DSpark 39% |
| Qwen Gyro-S | expert cache hit 91.6%, 8,115 / 24,576 experts cached (7.9 GB), PCIe 8% of the time, 4.6 GB read from disk, DFlash2 84% |
| Bonsai | KV 1,327 / 65,536 (2.0%), slot idle, MTP drafting |

The overlay showed "No model", then "Loading… · VRAM", then live tok/s with the phase (for example "69 tok/s · Answering · VRAM 14.9 / 16 GB"). After a request it showed the last request's decode, and "Unloaded" after unloading.

In the four-engine run the overlay window was gone from Q3 onward. A rerun of Q4 → Q3, and two Bonsai load/unload cycles, kept it open, so the first loss was most likely a manual close on the desktop during the test. It was not reproduced.

**Cleanup 2026-12-01.** The two `*-q4-vs-q3.csv` example exports were removed from the repo (they remain in git history). `test-monitor.ps1` and `test-extras.ps1` now test Caveling in place of Q3.
