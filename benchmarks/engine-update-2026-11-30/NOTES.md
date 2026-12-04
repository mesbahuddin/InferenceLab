# Engine update and launcher check — 2026-11-30 (source PC, RTX 4070 Ti SUPER)

## Engines

| Profile | Before | After | Archive SHA-256 |
|---|---|---|---|
| Inkling Q4 | Unsloth `b12675-mix-d14fe45` | Unsloth `b12827-mix-034de92` (`engines\unsloth-b12827-mix-034de92`) | `be3a71f42c59b6f658bef1affb921d10d28be599e8befef3d2ae786d1532b4c6` |
| Inkling Q3 | NInfer `2026-11-24.5+07bd967` | NInfer `2026-11-30.1+ea419b0` (`engines\ninfer-2026-11-30.1\ninfer-windows-x64-cuda13.4-sm75-80-86-89-120a-ea419b06f8ac`) | `fa5c17fc0df6b7e6ac91015c129242b82becc64a51c4e0192d58c0362469ee70` |
| Qwen Gyro-S | Strata control/engine 0.1.67 (v0.2.21) | Strata 0.1.70 (v0.2.23). Control at `%LOCALAPPDATA%\Strata\components\control\0.1.70`, engine at `...\engine\0.1.70-windows-x86_64-cuda-cuda13` | control `e820f85237464d8dcfbec3d65d39765a5b378a5f7de9067774c4d22781f6ed5a`, engine `b8a45d1c495af4ff37fe7a1db530646214ffee80a99145aefd856f2d9cfd6757` |

Old engine folders are kept. The previous launcher is `InferenceLab.previous-2026-11-25.exe`. Archives are in `staging\engines-2026-11-30`.
The launcher now takes Strata's Python, `server.py`, `data\expert-profile.bin`, and working directory from the versioned `components\control\0.1.70` folder (previously `%LOCALAPPDATA%\Programs\Strata\control`).
The existing Gyro pack and the DFlash2 `selq4` pack load unchanged under 0.1.70.

## Problem found on the old engines

NInfer `2026-11-24.5` at 128K failed to start, reproducibly, whenever free host RAM was about 11 GB (normal desktop apps open):
`failed to pin 512 MiB of host memory: the host has 382 MiB available`. It pinned expert sources up to all available host RAM, leaving nothing for `--host-cache-mib 512`.
On 2026-11-25 the pin limit came from the GPU shared segment with a 4 GiB reserve, so it did not show up then. A workaround (`--expert-host-mib 8192`) was confirmed.
NInfer `2026-11-30.1` contains the upstream fix ("a refused pin leaves room for later pins", PR #559) and starts at 128K with the profile unchanged. No workaround is in the launcher.

## Results (rebuilt `InferenceLab.exe`, driven through UI Automation)

Smoke prompt: "What is 17 times 19?…" with temperature 0. All answers were correct (323), and all finished with `stop`.

| Profile | Context / thinking | Ready | Peak VRAM | After Stop & unload |
|---|---|---:|---:|---|
| Inkling Q3 / NInfer | 64K Low | 10.1 s | 15.2 GiB | port free, no engine, VRAM back to baseline |
| Inkling Q4 / Unsloth | 64K Low | 16.8 s | 15.4 GiB | same |
| Qwen Gyro-S / Strata | 64K Off | 22.0 s | 14.3 GiB | same |
| Inkling Q3 / NInfer | 128K Medium | 10.0 s | 15.3 GiB | same |
| Inkling Q4 / Unsloth | 128K High | 14.7 s | 15.4 GiB | same |
| Qwen Gyro-S / Strata | 128K Low | 22.6 s | 14.3 GiB | same |

- Stop while starting (Gyro-S): the run returned to Idle, the port was freed, and no engine process remained.
- Closing the window with Q3 running: the GUI exited, the port was freed, and no engine process remained.
- Logs confirm DSpark for Q3, MXFP8 KV at full context, the Unsloth `n_ctx_slot` at 65536 or 131072, and Strata DFlash2 using the local `selq4` pack.
- With about 11 GB of free RAM, Strata warns that whole-resident RAM mode does not fit. It keeps 6.9 GiB of experts page-locked and uses adaptive swaps instead.

## Fourth profile: Ternary Bonsai 2.5 27B (added 2026-11-30)

- Model: `models\bonsai\Ternary-Bonsai-2.5-27B-Q2_0-mtp.gguf`, the largest packing in the repo, with the MTP head. SHA-256 `b0f83de8481c3200c529aef5fb495dbfedf2a4a3f017f7a3ea0a69c67be1d306`.
- Vision: `models\bonsai\Ternary-Bonsai-2.5-27B-mmproj-BF16.gguf`, SHA-256 `e287342d92332fa3577ed1d42e921dac9370c08da58ba9337fa450f6cc76cfd7`.
- Both files come from HF `prism-ml/Ternary-Bonsai-2.5-27B-GGUF` at revision `28a7093cc25bc151cc2b284c5570f12ce343fdcf`.
- Engine: PrismML llama.cpp `prism-b12232-f702476` (Windows CUDA 13.3, plus cudart DLLs) in `engines\prism-b12232-f702476`.
- Flags: see `Profile.cs`. The MTP settings come from the RTX 4090 preset (draft-mtp, n 0–3, p-min 0). The KV cache is `q8_0`/`q8_0`, with `--fit on --fit-target 768` and the model card's sampling values.

Direct engine test (`test-bonsai.ps1`). Image prompt: a red circle containing "42". Every answer was correct, and every run stopped cleanly.

| Context | Thinking | Ready | Peak VRAM | Text decode | MTP accepted | Image answer |
|---|---|---:|---:|---:|---:|---|
| 64K | Off | 11.1 s | 14.7 GiB | (5 tokens) | 3/3 | 42, red |
| 64K | Low (medium + 1024 budget) | 5.4 s | 14.7 GiB | 127.9 tok/s | 57/81 | 42, red |
| 64K | Default (xhigh) | 4.6 s | 14.7 GiB | 144.4 tok/s | 66/81 | 42, red |
| 128K | Off | 9.6 s | 15.7 GiB | 105.5 tok/s | 11/15 | 42, red |
| 128K | Low | 7.9 s | 15.8 GiB | 127.1 tok/s | 59/75 | 42, red |
| 128K | Default | 7.9 s | 15.8 GiB | 115.0 tok/s | 148/246 | 42, red |

The GUI test (rebuilt launcher with four rows) passed Bonsai at 64K Off, 128K Default, and 128K High, and re-passed all six runs of the other profiles. Stopping during a load and closing the window while running still release everything.
The previous three-profile launcher is kept as `InferenceLab.previous-2026-11-30-3profiles.exe`.

Not measured here: long-prompt (57K/115K-token) throughput on the new engines. Decode numbers from a 31-token prompt are not comparable with the 2026-11-25 benchmarks.

## Merge with the RTX 3060 version (github.com/mesbahuddin/InferenceLab, commit cb2ec9a)

The 3060 PC's launcher added a **Target system** picker, per-GPU tuning in `systems.json` / `SystemProfile.cs`, engine-folder fallback, and its own Bonsai profile (PTQ1_0 + mmproj-Q8_0, `q4_0` KV at 128K, budgeted thinking). It still used the older engines (Unsloth b12675, NInfer 2026-11-25.3, Strata 0.1.67).

Merged result:
- The 3060 version's structure is kept: system picker, `systems.json`, per-system tuning, `ResolveEngineFile` fallback, `--alias` on Inkling Q4, and profile id `bonsai-2.5` with alias `bonsai-2.5-27b`.
- The preferred engine paths now point to the 2026-11-30 engines. Strata uses 0.1.70 first and falls back to 0.1.67, with Python from the desktop app's control folder.
- Bonsai files are chosen per system. The RTX 3060 uses PTQ1_0-mtp + mmproj-Q8_0, with `q8_0`/`q4_0` KV. The RTX 4070 Ti SUPER uses Q2_0-mtp + mmproj-BF16, with `q8_0`/`q8_0`. Both live in `models\bonsai-2.5\`; the files on this PC were moved there from `models\bonsai\`.
- Bonsai uses the 3060 version's thinking budgets and budget message, plus the model card's sampling settings (temp 1.0, top-p 0.95, top-k 20).
- Bug fix: GPU auto-detection ran from the window constructor before the dispatcher started. Its UI update then ran off the UI thread and failed silently, so the first preset (RTX 3060) was always used. It now runs on `Loaded`. This went unnoticed on the 3060 because the RTX 3060 preset is the first one.
- Backups: `runscript\InferenceLab.Gui.pre-merge-2026-11-30\` and `InferenceLab.previous-2026-11-30-4profiles.exe`.

GUI test of the merged build on this PC (`test-gui-merged.ps1`, output in `gui-merged.txt`): the GPU was auto-detected and the **RTX 4070 Ti SUPER** preset was selected. All 9 profile/context/thinking cases passed. Every Stop & unload freed the port and the engine, and stopping during a start worked. Bonsai loaded `Q2_0-mtp` from `models\bonsai-2.5`; peak VRAM was 13.0 GB at 64K and 15.4 GB at 128K. Closing the window with Q3 running: the UI Automation `Close()` call didn't reach the window in this run, but a WM_CLOSE closed it in 7 s with the engine stopped, the port free, and VRAM back to idle.

## Max thinking level for Inkling (2026-12-01)

The launcher's Inkling budgets (64 / 512 / 2,048 tokens) are far below what hard coding needs: a public RTX 3060 study
solved 38/55 hard Python tasks at a 16K cap, 46 at 25K, and 49 at 48K. **Max** passes a 24,576-token budget with effort
`high` and is enabled only for the Inkling rows. The Pi config now allows Inkling 32,768 output tokens so the budget fits.
`test-thinking-max.ps1` / `thinking-max.txt`: Max is disabled for Qwen and Bonsai and enabled for both Inkling rows; NInfer
got `--default-thinking-budget 24576` and Unsloth `--reasoning-budget 24576`. A combinatorics prompt thought 5,343 tokens
on Q3 (56 s) and about 4K on Q4 (66 s), both past the old 2,048 cap, and both answered 432 (correct).

**Cleanup 2026-12-01.** The raw run logs (`runs\`), the Q3-era scripts (`test-gui.ps1`, `test-profiles.ps1`, `test-thinking-max.ps1`), `smoke-old-engines.jsonl` and the download scripts (`download-engines.ps1`, `download-bonsai.ps1`) were removed from the repo after Caveling replaced Q3. They remain in git history; HANDOFF has every download URL and hash.
