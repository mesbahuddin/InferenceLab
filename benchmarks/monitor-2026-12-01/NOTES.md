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
