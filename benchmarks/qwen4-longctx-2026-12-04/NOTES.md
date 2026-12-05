# Qwen4 35B-A3B long-context test (2026-12-05, RTX 4070 Ti SUPER 16 GB)

`longctx.py` hides eight engineering facts (and two near-miss decoys) at depths from 5% to 95% in ~120K or ~240K
tokens of filler (LiveCodeBench statements and InferenceLab source), then asks for all eight as JSON. Three repeats per
case, a different order each time, Default thinking. Results: `longctx.jsonl`; server logs: `<case>.log`.

| Case | Context | Facts found | Prompt read tok/s | Decode tok/s (full context) | Time per request |
|---|---|---|---|---|---|
| f16, ~120K | 128K | 24/24 | 544-656 | 53-70 | 3.2-3.9 min |
| q8_0, ~120K | 128K | 24/24 | 491-713 | 44-54 | 3.0-4.2 min |
| f16, ~240K | 256K | 24/24 | 482-529 | 33-53 | 7.7-8.6 min |
| q8_0, ~240K | 256K | 24/24 | 527-599 | 30-38 | 7.0-8.0 min |

- Recall is perfect at both lengths with either KV type: q8_0 costs no accuracy here.
- With the context full, f16 decodes faster (52 against 38 tok/s at 240K); with it empty, q8_0 is faster because it
  leaves more room for the MoE cache (see qwen4-speed-2026-12-04). On this card f16 is the better choice at 128K and
  256K; on the 12 GB RTX 3060, 256K probably needs q8_0 to fit at all (to be measured there).
- Reading a 240K-token prompt takes about 7.5 minutes; later turns reuse the cache.
