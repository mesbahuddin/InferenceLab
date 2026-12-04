# Caveling 2 Mini Q4 replaces Inkling Q3 (2026-12-01)

[Caveling-2-Mini](https://huggingface.co/caveman-so/caveling-2-mini) is Inkling 2 Mini with only its 168 BF16 attention
tensors fine-tuned to cut repetitive thinking. The experts, router, vision encoder and MTP drafter are byte-identical to
the base model. Its card reports 100.5% of base accuracy at xhigh with 43% fewer reasoning tokens (1.71x faster finished
answers). Agentic coding suites (SWE-bench, Terminal-Bench) were not evaluated by its authors.

There is no NInfer build, so it runs on the same Unsloth llama.cpp `b12827` engine and flags as Inkling Q4 (the card needs
`b12600+`). The NInfer Q3 profile was removed from the launcher; its model file stays in `models\ninfer\`.

## Files

From [caveman-so/caveling-2-mini-GGUF](https://huggingface.co/caveman-so/caveling-2-mini-GGUF) at revision
`ec4b4b4114cf8375abc1cf42d6c41971b778e2ba`, into `models\caveling\`:

| File | Bytes | SHA-256 |
|---|---:|---|
| `Caveling-2-Mini-Q4_K_M.gguf` | 18398579616 | `aab63d16dac44b32f57d53aa1982e9f18f130b88b992c10539f24feee87cd254` |
| `dspark-Caveling-2-Mini-Q8_0.gguf` | 404128928 | `a042ef0a944da93159ca28a31537098a80421e26dff6de577598bec08182ea87` |

Q4_K_M rather than the card's recommended NVFP4: neither the 4070 Ti SUPER (Ada) nor the 3060 (Ampere) has native FP4,
and Q4_K_M uses exactly the path already measured for Inkling Q4. NVFP4 (18,233,040,256 bytes) was not tested.

## Launcher test

`test-caveling.ps1` starts each model from the launcher (RTX 4070 Ti SUPER preset, 64K, Default thinking, DSpark 3 drafts) and runs
`run_compare.py` through the 8080 pass-through with Pi's **medium** settings: `reasoning_effort` medium, a 16,384-token
thinking budget, 32,768 output tokens, temperature 1.0, seed 42. Output: `compare.txt`, `results.jsonl`, `answers\`.

| Prompt | Caveling Q4 | Inkling Q4 |
|---|---|---|
| LRU cache module with tests | **33.6 s**, 2,720 tokens (thinking 923), 84.6 tok/s, draft 78% | 55.1 s, 4,232 tokens (thinking 2,465), 83.3 tok/s, draft 66% |
| Find the bug (short) | **8.4 s**, 511 tokens (thinking 342), 64.3 tok/s | 14.0 s, 1,054 tokens (thinking 867), 77.1 tok/s |
| Falling-sand single-file app | 425.5 s, 28,509 tokens (thinking 8,686, answer 19,816), 68.5 tok/s, ended at `stop` | stopped by the user before it finished |

Load time 10 s for Caveling, 16 s for Inkling Q4. Per-token speed is the same; Caveling finishes sooner because it
thinks 60-63% less on these prompts. Single runs only; the falling-sand output was not scored.

## Not done

- The RTX 3060 preset uses Caveling with DSpark off, like Inkling Q4 there. Caveling is 0.8 GB larger than the
  Inkling Q4 file, so more of it will run from system RAM on 12 GB. Measure there before turning DSpark on.
- 128K, Max thinking, Pi tool use and image input were not re-run with Caveling.
