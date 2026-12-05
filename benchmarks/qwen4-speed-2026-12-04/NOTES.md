# Qwen4 35B-A3B speed sweep (2026-12-05, RTX 4070 Ti SUPER 16 GB, i9-14900KF, 32 GB DDR5)

`speed_sweep.py` starts the engine with the launcher's Qwen4 arguments plus one change per variant, sends the warm-up,
then measures decode (three 1,024-token runs, median) and prompt reading (~8.9K tokens). Results: `sweep.jsonl`;
server logs: `<variant>.log`. Run-to-run noise is large: the identical baseline gave 75.3 and 85.0 tok/s.

## Threads and affinity (64K, f16 KV)

| Variant | Decode tok/s | Prompt read tok/s |
|---|---|---|
| base (engine default, 24 threads) | 75.3 / again 85.0 | 466 / 664 |
| -t 8 | 84.3 | 582 |
| -t 8, one per P-core (-C 0x5555 --cpu-strict 1) | 87.8 | 718 |
| same, -tb 24 | 88.1 | 618 |
| same, --poll 100 | 87.6 | 713 |
| -t 12 | 85.9 | 668 |
| -t 16 | 79.6 | 559 |
| -t 16 on P-core threads | 87.1 | 659 |
| -t 32 | 88.3 | 712 |

All within the noise of the repeated baseline. **No thread change is worth making.**

## MoE cache (64K, f16 KV)

auto chose 9,321 MiB. A fixed 8,704 MiB gave 86.1 tok/s; a fixed 9,216 MiB gave 55.8 (a fixed value skips the fit
margin, so it most likely spilled into Windows shared GPU memory). **Keep `--moe-cache-mib auto`.**

## Context size and KV type (empty context)

| Context | KV | MoE cache (auto) | Decode tok/s | Prompt read tok/s |
|---|---|---|---|---|
| 32K | f16 | 10,126 MiB | 90.7 | 771 |
| 64K | f16 | 9,321 | 85.0 | 664 |
| 64K | q8_0 | 9,962 | 92.1 | 739 |
| 128K | f16 | 7,608 | 81.1 | 456 |
| 128K | q8_0 | 8,838 | 85.3 | 560 |
| 256K | f16 | 4,117 | 58.7 | 505 |
| 256K | q8_0 | 6,592 | 72.8 | 422 |
| 512K | q8_0 | 2,225 | 36.9 | 428 |

These are speeds with an empty context. With the context actually full, f16 is faster (see qwen4-longctx-2026-12-04).
