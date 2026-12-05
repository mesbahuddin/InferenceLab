# InferenceLab handoff for the RTX 3060 PC

Updated 2026-11-30 for the engine update (Unsloth `b12827`, NInfer `2026-11-30.1`, Strata 0.1.70) and the new Ternary Bonsai 2.5 27B profile (PrismML llama.cpp `prism-b12232`). Merged the same day with the RTX 3060 PC's version from `github.com/mesbahuddin/InferenceLab` (target-system picker, per-GPU tuning, measured 3060 results). Use this guide to install and verify InferenceLab on the second PC. Updated 2026-12-01 with the Pi coding agent setup, the Inkling **Max** thinking level (24K budget), and the DSpark drafter for Inkling Q4 on the RTX 4070 Ti SUPER preset. Later on 2026-12-01 **Caveling 2 Mini · Q4** (an Inkling 2 Mini fine-tune that thinks about 40–60% less) replaced the NInfer Inkling Q3 profile, so NInfer is no longer needed. Updated 2026-12-04 with a fifth profile, **Qwen4 35B-A3B · IQ4_XS**, on Unsloth llama.cpp `b12966-mix-e49c75f` with the MoE expert cache (about 90 tok/s on the 4070 Ti SUPER; `benchmarks\qwen4-2026-12-04\NOTES.md`). Later on 2026-12-04 the Monitor docked beside the launcher, the system presets were named by GPU only, and this guide gained **[Bringing the RTX 3060 PC up to date (2026-12-04)](#bringing-the-rtx-3060-pc-up-to-date-2026-12-04)**: the step-by-step update for the 3060, the Qwen4 checks to run there, a manual test of 128K–512K context, and the Qwen4 accuracy, speed and long-context results from the 4070 Ti SUPER (finished 2026-12-05: keep the current Qwen4 settings; `q8_0` KV is safe for long context). On 2026-12-05 the launcher and Pi config gained a **256K** context option for Qwen4 only (f16 KV on the 4070 Ti SUPER, `q8_0` on the 3060).

**Getting the files.** `main` on `github.com/mesbahuddin/InferenceLab` is current as of 2026-12-04 and holds this guide, `systems.json`, the launcher source, the Pi config, and the benchmark notes. On the 3060 PC, `git pull` is enough. `main` is the only branch: the ten feature branches (Pi, Inkling budgets, DSpark, the engine merge, the HANDOFF update and the three Monitor phases) were already in `main` and were deleted on 2026-12-01. On a clone that still lists them, run `git fetch --prune` to drop the stale `origin/...` names, then `git branch -d <name>` for any local copies (`git branch --merged main` lists them). `InferenceLab-Handoff.zip` carries the same guide, `systems.json`, launcher source, Pi config, Pi setup scripts (`set_budgets.py`, `setup-pi-desktop.ps1`), the Monitor test (`benchmarks\monitor-2026-12-01\`) and the Caveling test (`benchmarks\caveling-2026-12-01\`) for a PC without the repo; it may lag behind `main`, so prefer `git pull`. Neither includes engines or models; get those from steps 2 and 3.

> **Status of the RTX 3060 PC.** It was set up from the 2026-11-25 handoff and fully measured (`benchmarks\RTX3060-RESULTS.md`; its raw run logs were removed from the repo on 2026-12-01 and stay in git history). It still runs the older engines: Unsloth `b12675`, NInfer `2026-11-25.3`, Strata 0.1.67. To bring it up to date, download the new engines from step 2, keep its existing models and packs, rebuild the launcher from this source, and re-run the validation. The merged launcher still finds the older engines and Strata 0.1.67 if the new ones are missing, so it can be rebuilt first. It has never run Caveling, Qwen4, the request Monitor or the docked layout; [Bringing the RTX 3060 PC up to date](#bringing-the-rtx-3060-pc-up-to-date-2026-12-04) lists the steps in order.

## Requested end state

Set up the same **InferenceLab Windows launcher** on the target PC. It must list the same five model profiles (Ternary Bonsai 2.5 27B was added on 2026-11-30, Qwen4 35B-A3B on 2026-12-04), offer **64K and 128K** context, plus **256K for Qwen4 only** (added 2026-12-05 after the long-context test below passed with both KV types) and the **Thinking** selector, start one local engine at a time, and stop it and unload the model from the same window. Preserve the model variants and engines. Tune memory and worker settings only where the 12 GB card or the target CPU requires it, and record any changes and the measured results.

- **Source PC**: RTX 4070 Ti SUPER, 16 GB VRAM, Intel i9-14900KF, 32 GB DDR5-6600, Windows x64, NVIDIA driver 617.42. Active lab at `F:\InferenceLab`. This file lives at `F:\InferenceLab\HANDOFF.md`.
- **Target PC**: desktop RTX 3060 **12 GB**, Ampere `sm_86`, 32 GB DDR4. Confirm CPU, Windows version, RAM channels/speed, PCIe link, available RAM, driver, and NVMe space once there. The source PC’s CPU, RAM speed, drive letters, and Windows account name do not carry over. [RTX 3060 specifications](https://www.nvidia.com/en-us/geforce/graphics-cards/30-series/rtx-3060-3060ti/)
- Start with the handoff and launcher source only. All model weights, engine packages, and generated packs are acquired or built on the target PC.

## What the launcher does

Open `InferenceLab.exe` directly from the lab root. The launcher resolves the `models`, `engines`, `packs`, and `dflash2` directories beside the executable. Keep it at that root even if the target drive is different. Its API is `http://127.0.0.1:8080/v1`. **Open chat** opens the built-in web UI for every profile (Unsloth llama-server for Inkling and Caveling, Strata, and PrismML llama-server for Bonsai, with image upload). Each launch writes logs under `%LOCALAPPDATA%\InferenceLab\Runs\<timestamp>-<profile>`. Strata also writes that run's `strata.json` and `engine.log`.

**Target system** sits above the model list. At startup the launcher runs `nvidia-smi`, shows the detected GPU, and selects the matching preset: **RTX 3060 (12 GB)** or **RTX 4070 Ti SUPER (16 GB)**. The choice can be changed by hand while idle. Each preset holds the per-machine settings (KV types, fit margin, Gyro worker count, Bonsai files, extra arguments). They're read from `systems.json` beside `InferenceLab.exe`, and built-in defaults in `SystemProfile.cs` are used if the file is missing or invalid. Run folders are named `<timestamp>-<system>-<profile>`. Engine paths prefer the versions listed below; if a folder is missing the launcher uses the newest matching `engines\unsloth-*` or `prism-*` folder instead.

**Using the models from Pi** (the `pi` coding agent). Copy `benchmarks\pi-integration-2026-11-30\pi-models.json` to `%USERPROFILE%\.pi\agent\models.json`, or merge its three providers into an existing file. It adds the **InferenceLab 64K** and **InferenceLab 128K** providers, each listing all five models at `http://127.0.0.1:8080/v1`, and **InferenceLab 256K** (added 2026-12-05), which lists only Qwen4 to match the launcher's Qwen4-only 256K option. Start the model in the launcher first, then pick the same model and context size in Pi's `/model`, or pass `--model inferencelab-64k/<id>`. Only the model that's running answers. **Start the launcher on Default and choose thinking in Pi** (`/thinking` or `--thinking`). The two providers list Caveling (`Caveling-2-Mini-Q4_K_M`) where Inkling Q3 used to be; `set_budgets.py` treats it like Inkling. For Inkling, Caveling and Bonsai each Pi level also sends a per-request thinking budget, which overrides the launcher's: minimal 64 (Inkling only), low 2,048, medium 16,384, high 24,576. Medium was 8,192 until a real Pi task failed: asked to build a single-file app, Inkling Q4 drafted the code inside its thinking, hit the 8K budget mid-sentence, and ended the turn with no answer; on "resume" it started over, because earlier thinking isn't sent back. Both Inkling profiles now also pass a budget message (`--reasoning-budget-message` on Unsloth, `--thinking-budget-message` on NInfer, the same text Bonsai uses), so a model that reaches its budget writes its answer or tool call instead of stopping silently. Retest on 2026-12-01 (`benchmarks\pi-integration-2026-11-30\budget-finish.txt`): both engines answered after a forced 512-token cap, and in Pi the build hit the 16K budget three times and continued with a tool call each time. It still didn't finish: after 21 turns the 64K context filled (45.8K prompt + 15.6K output) and the last turn ended at `length`, because Pi only compacts when fewer than 16,384 tokens are free (its default `compaction.reserveTokens`). So also set `"compaction": { "reserveTokens": 32768 }` in `%USERPROFILE%\.pi\agent\settings.json`, matching the 32,768-token output limit, and run whole-app builds at 128K (the launcher's 128K plus Pi's **InferenceLab 128K** provider). The llama.cpp builds read the request field `thinking_budget_tokens`; the config also sends `thinking_budget`, which only NInfer read, and the engines ignore it. Inkling, Caveling and Bonsai get 32,768 output tokens in Pi so high fits. Inkling and Caveling have no Off. Bonsai's low/medium/high also send effort `medium`/`medium`/`xhigh`, because its template rejects `high`. Qwen honors Pi's effort directly. Qwen4 (`qwen4-35b-a3b`, added 2026-12-04, with image input) maps Pi's minimal and low to effort `low`, medium to `high` and high to `xhigh`, because its template rejects `medium`; it gets no per-request budget. `set_budgets.py` in the same folder rewrites an existing `models.json` with these budgets. On 2026-11-30 Pi 1.7.0 used the `read` tool correctly with all four models, and Bonsai read an image (`benchmarks\pi-integration-2026-11-30\`).

**Starting Pi on Windows.** The pi.dev installer puts `pi` in `%USERPROFILE%\.pi\agent\bin` but doesn't add that folder to PATH, so `pi` isn't found in a terminal. Run `benchmarks\pi-integration-2026-11-30\setup-pi-desktop.ps1` as the normal user (not admin). It is safe to run again. It:

- adds that folder to the user PATH, so `pi` works in new terminals and typed into File Explorer's address bar (which starts Pi in the folder being viewed);
- draws a π icon (`%USERPROFILE%\.pi\agent\pi.ico`) and puts a **Pi** desktop shortcut that opens Pi in Windows Terminal in the home folder;
- adds **Open Pi here** to the right-click menu of folders, folder backgrounds, and drives (per-user registry keys `HKCU\Software\Classes\{Directory,Directory\Background,Drive}\shell\OpenPiHere`), which opens Pi in that folder;
- if **Nilesoft Shell** is installed (the RTX 4070 Ti SUPER PC has it; it replaces the right-click menu and ignores per-user registry entries), writes `%USERPROFILE%\.pi\agent\pi.nss` and prints the one admin command that copies it to `C:\Program Files\Nilesoft Shell\imports\` and imports it from `shell.nss`. Nilesoft reads its settings only when Explorer starts, so restart Windows Explorer afterwards.

Pi works on the files in the folder it starts in, so start it from the project you're coding in (right-click menu or address bar) rather than from the desktop shortcut. Set up and confirmed on the RTX 4070 Ti SUPER PC on 2026-12-01; Windows Terminal is required.

Use **Stop & unload** to cancel a start or unload a running engine. Closing the launcher also stops its engine and child processes. The launcher checks ports 8080 and 18181 before starting and waits for the expected model ID on `/v1/models`. Keep all services bound to loopback. Check who owns a busy port before stopping any other process.

**Monitor.** The **Monitor** button shows the Monitor docked to the right of the launcher's controls (since 2026-12-04): the window grows by the panel's width (804 px by default, which gives the full layout), shifts left if that would leave the screen, and shrinks back when Monitor is clicked again. A divider between the controls and the panel trades width between them. Below 780 px the panel uses a compact layout: 2 hardware tile columns instead of 3, 3 session stats per row instead of 5, and no Draft or Total columns in the request table. The launcher always starts with the Monitor docked, 957 px tall (1,400 × 957 in all, centred and capped to the screen), so the controls and the Monitor fit without scrolling. **Pop out** in the panel's header moves it into its own window (the full layout, better for **Runs**), and **Dock** there brings it back. The choice (docked or window) and the panel width are kept in `%LOCALAPPDATA%\InferenceLab\settings.json`, not in `systems.json`. Either way the Monitor has two views, **Live** and **Runs**. It can stay open across model starts, and Live keeps the last session's figures after unloading. Double-clicking the Overlay opens the Monitor the way it was last used and brings the launcher forward. `benchmarks\monitor-dock-2026-12-04\test-dock.ps1` checks docking, the screen edge, pop out and dock, the remembered mode, the Overlay and live readings (16 checks, all passed on 2026-12-04).

- **Hardware**, sampled every second with a 2-minute sparkline:
  - VRAM used/total and peak; GPU load and core clock; power; GPU temperature. These come from one long-running `nvidia-smi -lms 1000` on GPU 0.
  - Engine RAM: the working set of every process in the engine's job, summed (Strata's Python server and its workers included), with the peak.
  - Engine CPU %: from the job's CPU time, as a share of all logical cores.
- **Requests**:
  - The current request: its phase (reading prompt, thinking, answering) and live tok/s over the last 3 s.
  - The last request: decode and prompt-reading tok/s, time to first token, DSpark/MTP/DFlash draft acceptance, and the finish reason. `length` (stopped at the output limit) and `aborted` are shown in amber.
  - Session totals: requests, average and best decode, tokens generated, prompt tokens read, and the largest prompt+output against the context size.
  - A table of the last 50 requests.
  - Every request is also appended to `requests.jsonl` in the run folder (**View logs**).
- **Engine** card: what the engine reports about itself, polled every 2 s straight from its internal port (not through 8080, so it never counts as a request):
  - Inkling Q4, Caveling, Qwen4 and Bonsai (llama-server `/slots`): KV cache in use against the context, whether the slot is busy, prompt tokens reused from the cache, and the drafting type. llama-server has no KV metrics on `/metrics`, even with `--metrics`, so the slot's tokens are what is shown.
  - Qwen (Strata `/metrics`): the last request's expert cache hit rate, PCIe share and disk reads, how many of the 24,576 experts are cached on the GPU, and DFlash2 acceptance since load.
- **Overlay** (button at the top right of the Monitor): a small always-on-top box with live tok/s while generating (amber while thinking, green while answering), the phase, and VRAM. When idle it shows the last request's decode tok/s. Drag to move; right-click to open the Monitor or close it; double-click opens the Monitor. Its position is kept in `%LOCALAPPDATA%\InferenceLab\overlay.json`, and it closes with the launcher.
- **Runs** (history and comparison). Each run folder in `%LOCALAPPDATA%\InferenceLab\Runs` also gets `run.json` (model, engine, system, context, thinking default, start/ready/stop times) and `hardware.csv` (one row per second: VRAM, GPU load, power, temperature, clock, engine RAM and CPU).
  - The Runs view lists every run folder, newest first, with median and best decode, median prompt reading, first token, draft acceptance, peak VRAM and RAM, and GPU power under load. "Only runs with requests" hides runs that served nothing.
  - Select one run for its details, or Ctrl/Shift-click up to six to compare them side by side. The best value in each row is green, and the others show the % difference from the first run selected. Use it to compare, for example, DSpark against plain decoding, or 64K against 128K, on real Pi work.
  - Medians skip requests with fewer than 32 generated tokens (for decode and draft) or fewer than 256 new prompt tokens (for prompt reading), because short ones say little about speed. "Power under load" averages the seconds where GPU load was 50% or more.
  - **Export runs…** writes one CSV row per run; **Export requests…** writes every request of those runs with the run's model, system, context and thinking. Both use the selected runs, or all shown runs when none is selected.
  - Runs from before 2026-12-01 15:20 have no `run.json` or `hardware.csv`: their model and system come from the folder name, and context, thinking and hardware show "–".

To time requests, the launcher now listens on 8080 itself and copies every byte, unchanged, to the engine, which runs on the internal port **18181**. Clients still use `http://127.0.0.1:8080/v1`.

- While the engine loads, 8080 answers `503` with a short message.
- Numbers come from the engine where it reports them: llama-server `timings` and OpenAI `usage`. Otherwise they come from the arrival times of streamed chunks.
- For non-streamed responses, the split between thinking and answer is estimated from text length.
- The request types read are OpenAI chat/completions/responses, llama.cpp `/completion`, and Anthropic `/v1/messages`. Other traffic (the web UIs, `/v1/models`) passes through unobserved.
- If anything about a connection is unexpected, that connection is simply no longer observed; the copy carries on.

Set `"requestMonitor": false` at the top of `systems.json` to go back to engines owning 8080 directly. The Monitor then shows hardware only. The pass-through was checked on 2026-12-01 with all four engines: plain, streamed and Pi tool-calling requests, the llama-server web chat, and both ports free after unloading (`benchmarks\monitor-2026-12-01\NOTES.md`, rerun with `test-monitor.ps1`; the engine card and overlay with `test-extras.ps1`). The first request after a load is always slow (warm-up), so judge speed from later ones.

**Thinking** sets the launch default. The selector offers Default, Off, Low, Medium, High, and Max. Off is available for Qwen, Qwen4 and Bonsai only. Max is available for Inkling and Caveling only. For both the launcher passes a 64-token budget for Default and Low, 512 for Medium, 2,048 for High, and 24,576 with effort `high` for **Max**, always with the budget message "I have finished planning. Now I will write the complete response and tool calls." so a capped turn still ends in an answer. Use Max for hard coding and long reasoning. A public 12 GB RTX 3060 study (YouTube, "Best Inkling 2 Mini GGUF Quant for 12GB RTX 3060", 2026-11-30) solved 38/55 hard Python tasks at a 16K cap, 46 at 25K, and 49 at 48K, so ~25K is the sweet spot. The client's output limit must also allow it: the Pi config gives Inkling 32,768 output tokens. Keep temperature at the model card's 1.0; greedy (temperature 0) is what caused the long repetition loops in that author's earlier tests. Unsloth also receives explicit effort for non-default selections. Strata receives `none`, `low`, `medium`, or `high`, with its own handling of the effort. Bonsai's mapping is in the profile table below.

The profile table shows the settings shared by both systems. Values that differ per system come from `systems.json`:

| Setting | RTX 3060 | RTX 4070 Ti SUPER | Why |
|---|---|---|---|
| Gyro-S `--pool-workers` | automatic (5 on the Ryzen 5 3600) | 15 | 15 workers on 12 threads gave 0.7–1.0 tok/s and a stall on the 3060; automatic sizing gave 18.5–19.5 tok/s |
| Bonsai weights | `PTQ1_0-mtp` (6.2 GB) | `Q2_0-mtp` (7.9 GB, the largest) | Fits fully in 12 GB |
| Bonsai projector | `mmproj-Q8_0` (629 MB) | `mmproj-BF16` (931 MB) | Same |
| Bonsai KV at 64K / 128K | `q8_0` / `q4_0` | `q8_0` / `q8_0` | With `q8_0` at 128K the 3060 spilled layers to CPU (9.4–12 tok/s); `q4_0` keeps all layers on the GPU (73–94 tok/s) |
| Inkling Q4 DSpark drafter (`dsparkDraft`) | off (`0`), not yet measured on the 3060 | 3 draft tokens | On the 4070 Ti SUPER, 3 drafts gave code +51% (61 → 93 tok/s), long-context code +18%, prose −17%, overall +14% at 64K and +11% at 128K (`benchmarks\inkling-q4-speed-2026-12-01\NOTES.md`). The 3060 already runs Q4 partly from system RAM, and the 0.5 GB drafter would push more experts off the GPU, so measure before turning it on there. |
| Caveling DSpark drafter (`caveling.dsparkDraft`) | off (`0`), not yet measured on the 3060 | 3 draft tokens | Same reasoning as Inkling Q4. Caveling is 0.8 GB larger than the Inkling Q4 file, so more of it runs from system RAM on 12 GB. |
| Qwen4 (`qwen4` block) | same as the 4070 Ti SUPER, not yet measured on the 3060 | `UD-IQ4_XS`, f16 KV, `moeCacheMib` `auto`, `mtpDraft` 0, `mmproj-BF16.gguf` | `auto` sizes the GPU expert cache from the VRAM left after the fit, so it should adapt to 12 GB. Check that the warm-up (`warmUpTokens` 256) still gets the first request to full speed; with more of the model in system RAM it may need more tokens. MTP (`mtpDraft` 1) beat plain decoding only without the MoE cache; try it on the 3060 if the cache ends up small. |

Supported chat or API fields can override the launch default. Benchmark each comparison with the same thinking setting and note requests that hit the generation cap.

## Profiles and exact source settings

| Launcher row | Exact model and engine | Engine settings that matter for reproducing the profile |
|---|---|---|
| **Inkling 2 Mini · Q4** | `Inkling-2-Mini-UD-Q4_K_XL.gguf` with Unsloth llama.cpp **`b12827-mix-034de92`** Windows x64 CUDA 13 portable (benchmarks below used `b12675-mix-d14fe45`) | `--fit on --fit-target 768 --flash-attn on --cache-type-k q4_0 --cache-type-v q4_0 --ubatch-size 128 --batch-size 512 --cache-ram 0 --jinja --no-reasoning-preserve`. Context via `--ctx-size`, one slot. Speculative decoding per system: `--spec-type none`, or with `dsparkDraft` above 0 `--spec-type draft-dspark --model-draft models\inkling-mainline\dspark-Inkling-2-Mini-Q8_0.gguf --n-gpu-layers-draft 99 --spec-draft-n-max <dsparkDraft>`. `--moe-cache-mib auto` was tested on 2026-12-01 and is left off: it didn't raise decode and cut prompt processing by a third. |
| **Caveling 2 Mini · Q4** | `Caveling-2-Mini-Q4_K_M.gguf` from `models\caveling\`, with the same Unsloth llama.cpp **`b12827-mix-034de92`** | Exactly the Inkling Q4 arguments, with `--alias Caveling-2-Mini-Q4_K_M` and the tuning from the `caveling` block of `systems.json`. With `dsparkDraft` above 0 the drafter is `models\caveling\dspark-Caveling-2-Mini-Q8_0.gguf`. Replaced the NInfer Inkling Q3 profile on 2026-12-01 (`benchmarks\caveling-2026-12-01\NOTES.md`). |
| **Qwen4 35B-A3B · IQ4_XS** | `Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf` (model + MTP head) plus `…-00002-of-00002.gguf` (the 11.5 GB n-gram engram, opened automatically) from `models\qwen4\UD-IQ4_XS\`, with `models\qwen4\mmproj-BF16.gguf`, on Unsloth llama.cpp **`b12966-mix-e49c75f`** Windows x64 CUDA 13 portable (the first Unsloth build with Qwen4; the other Unsloth profiles stay on `b12827`) | `--mmproj <projector> --alias qwen4-35b-a3b --parallel 1 --fit on --fit-target 768 --moe-cache-mib auto --flash-attn on --cache-type-k f16 --cache-type-v f16 --cache-ram 0 --jinja --spec-type none --no-reasoning-preserve`. Sampling from the model card: thinking `--temp 1.0 --top-p 0.95 --top-k 20 --min-p 0`; Off uses `--reasoning off --temp 0.7 --top-p 0.8 --top-k 20 --min-p 0 --presence-penalty 1.5`. Thinking: Default leaves the template's `high`; Low passes effort `low`, Medium `high`, High `xhigh`; no Max. The model accepts only `xhigh`/`high`/`low`/`off` (a request with `medium` gets HTTP 400). Don't add `-ot` for the engram as Unsloth's guide suggests: any tensor override makes `--fit` abort, and the model overflowed VRAM (13 tok/s). `--lazy-mode` (default auto) already reads the engram from the SSD on demand. After load the launcher sends one warm-up request straight to the engine (a short coding prompt, `warmUpTokens` 256 tokens, shown as "Warming up…" for about 8–10 s): the engine sets each expert up on first use, and without it the first request read its prompt at ~27 tok/s and decoded from ~35 tok/s. Set `warmUpTokens` to 0 to skip it. |
| **Qwen 3.8 Flash-Next · Gyro-S** | `Qwen3.8-Flash-Next-Gyro-S-TQ1_0.gguf` with Strata CUDA engine and Python control **`0.1.70`** (release v0.2.23; benchmarks below used 0.1.67) | `--pack` points to the prepared Gyro pack. `--native` and `--ple-gguf` point to the same GGUF. `--expert-cache auto --prefill auto --kv k8v4 --resident-experts --prompt-cache-spread`, plus `--pool-workers` per system (see the table above), one slot. DFlash2 with `--spec 6 --draft-conf 0.70 --kv-resident 32768`. The launcher uses control and engine 0.1.70 and falls back to 0.1.67 if that's all that is installed. |
| **Ternary Bonsai 2.5 · 27B** | A Ternary Bonsai 2.5 27B MTP GGUF plus a vision projector from `models\bonsai-2.5\` (the files are chosen per system, see above), with PrismML llama.cpp **`prism-b12232-f702476`** Windows x64 CUDA 13.3 | `--mmproj <projector> --alias bonsai-2.5-27b --parallel 1 --fit on --fit-target 768 --flash-attn on --cache-type-k/-v <per system> --cache-ram 0 --jinja --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0 --spec-type draft-mtp --spec-draft-n-min 0 --spec-draft-n-max 3 --spec-draft-p-min 0 --no-reasoning-preserve`. Context via `--ctx-size`. The MTP settings come from PrismML's consumer-GPU preset, and the sampling values from the model card. Thinking (from the 3060 version): Default leaves the model's `xhigh` effort with an 8,192-token budget; Off passes `--reasoning off`; Low passes `medium` with a 256 budget; Medium passes `medium` with 4,096; High passes `xhigh` with 8,192. Each budget comes with `--reasoning-budget-message` (a short "finished planning" line) and a matching `--reasoning-max-tokens-floor`, so a small client `max_tokens` doesn't end inside the thinking block. The model supports only `xhigh` and `medium`; the card says `low` behaves like `xhigh`. **Open chat** opens llama-server's web UI, which accepts images. |

Exact construction, drive-independent paths, and the UI behavior live in `runscript\InferenceLab.Gui\Profile.cs`, `SystemProfile.cs` (presets and GPU detection), the lab-root `systems.json`, `MainWindow.xaml`, `MainWindow.xaml.cs`, `EngineSession.cs`, and `EngineProcess.cs`. The Monitor is `MonitorWindow.cs` (`MonitorView`, the Monitor's contents, and `MonitorWindow`, the window it pops out into), `LauncherSettings.cs` (the saved docked/window choice and the monitor-aware screen area), `HardwareMonitor.cs` (GPU and engine-job sampling), `RequestMonitor.cs` (the 8080 pass-through), `HttpStreamParser.cs` (HTTP framing), `RequestRecord.cs` (per-request figures), `RunHistory.cs` (reading run folders and CSV export), `RunsView.cs` (the Runs view), `EngineStats.cs` (the engine card), and `OverlayWindow.cs` (the overlay). `runscript\Run-Inference.ps1` is the earlier broad test menu. It has different presets and expects a Strata CLI for some cases. The five-profile GUI is the deliverable.

## Clean install on the RTX 3060 PC

Start with the handoff, `systems.json`, and the 17 WPF source/project files under `runscript\InferenceLab.Gui\`. `InferenceLab-Handoff.zip` contains them, plus `benchmarks\RTX3060-RESULTS.md` and the optional `benchmarks\prompts\falling-sand-prompt.md` workload. Extract to an InferenceLab folder on a fast internal SSD, then use it as the lab root. The target downloads its own engines and weights, generates the Gyro runtime packs locally, and builds `InferenceLab.exe` from the supplied source. Allow about **150 GiB free** for the installation and temporary archives. Expect roughly **107 GB of downloads**. Drive letters and Windows usernames can differ.

### 1. Windows prerequisites

Use Windows 11 x64, a current NVIDIA driver that supports CUDA 13, the x64 Microsoft Visual C++ 2015–2022 Redistributable, and the **.NET 8 x64 SDK** for building the WPF launcher. The framework-dependent launcher uses the **.NET 8 x64 Desktop Runtime**. Check `dotnet --list-sdks` and `dotnet --list-runtimes` for the SDK and `Microsoft.WindowsDesktop.App` 8.x. The source Unsloth/Strata environment had CUDA 13.2 runtime DLLs visible on PATH. The 3060 PC had no CUDA Toolkit; there, copying `cublas64_13.dll` and `cublasLt64_13.dll` from Strata's CUDA 13 engine folder into the Unsloth engine folder was enough for Unsloth to find the GPU. The 3060 also used a user-scoped .NET 8 install under `%LOCALAPPDATA%\Microsoft\dotnet` with `DOTNET_ROOT` set. If needed for those engines, install NVIDIA's CUDA 13 runtime/Toolkit and make `%CUDA_PATH%\bin\x64` and `%CUDA_PATH%\bin` visible to the launcher. [NVIDIA drivers](https://www.nvidia.com/en-us/drivers/) · [.NET 8 SDK and Desktop Runtime](https://dotnet.microsoft.com/en-us/download/dotnet/8.0) · [Visual C++ Redistributable](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist)

### 2. Download the engines

Use a staging folder for the archives. Check their SHA-256 values before extracting them. The listed destinations are relative to the chosen lab root or the target user's `%LOCALAPPDATA%`.

| Public archive | SHA-256 | Extraction and expected executable |
|---|---|---|
| [Unsloth b12827 Windows x64 CUDA 13 portable](https://github.com/unslothai/llama.cpp/releases/download/b12827-mix-034de92/app-b12827-mix-034de92-windows-x64-cuda13-portable.zip) (449,320,394 bytes) | `be3a71f42c59b6f658bef1affb921d10d28be599e8befef3d2ae786d1532b4c6` | Extract to `engines\unsloth-b12827-mix-034de92\`, with `llama-server.exe` and its companion DLLs directly inside. |
| [Unsloth b12966 Windows x64 CUDA 13 portable](https://github.com/unslothai/llama.cpp/releases/download/b12966-mix-e49c75f/app-b12966-mix-e49c75f-windows-x64-cuda13-portable.zip) (449,509,527 bytes), for Qwen4 | `190c1b2ea6bcfa0014ff6943db25870db0002caf8f988d07bb8446b71024894c` | Extract to `engines\unsloth-b12966-mix-e49c75f\`, with `llama-server.exe` directly inside. |
| [Strata 0.1.70 Windows control ZIP](https://github.com/Niko1221/Strata/releases/download/v0.2.23/strata-control-0.1.70-windows-x86_64.zip) (68,055,221 bytes) | `e820f85237464d8dcfbec3d65d39765a5b378a5f7de9067774c4d22781f6ed5a` | Extract to `%LOCALAPPDATA%\Strata\components\control\0.1.70\`. `python\python.exe`, `serve\server.py`, `data\expert-profile.bin`, `tools\iq_pack.py`, `bin\strata.cmd`, and the bundled Python packages belong directly under that folder. The launcher no longer uses `%LOCALAPPDATA%\Programs\Strata\control\`. |
| [Strata 0.1.70 Windows CUDA 13 engine](https://github.com/Niko1221/Strata/releases/download/v0.2.23/strata-engine-0.1.70-windows-x86_64-cuda-cuda13.tar.gz) (494,708,298 bytes) | `b8a45d1c495af4ff37fe7a1db530646214ffee80a99145aefd856f2d9cfd6757` | Extract with `tar -xzf` to `%LOCALAPPDATA%\Strata\components\engine\0.1.70-windows-x86_64-cuda-cuda13\`. Ensure `strata.exe`, the cuBLAS DLLs, and `engine-component.json` sit directly in that folder. Use the general `strata-engine` archive for Gyro-S. |
| [PrismML llama.cpp b12232 Windows CUDA 13.3](https://github.com/PrismML-Eng/llama.cpp/releases/download/prism-b12232-f702476/llama-prism-b12232-f702476-bin-win-cuda-13.3-x64.zip) (218,615,991 bytes) | `20601cbf586ca4383b6c0cd9fc8020d24a45b5240da37b445bd01cf4676c5a6c` | Extract to `engines\prism-b12232-f702476\`, with `llama-server.exe`, `ggml-cuda.dll`, and `mtmd.dll` directly inside. |
| [PrismML CUDA 13.3 runtime DLLs](https://github.com/PrismML-Eng/llama.cpp/releases/download/prism-b12232-f702476/cudart-llama-bin-win-cuda-13.3-x64.zip) (390,970,417 bytes) | `1462a050eb4c684921ba51dcc4cc488a036674c3e73e9945ee705b854808d03e` | Extract into the same `engines\prism-b12232-f702476\` folder, so `cudart64_13.dll`, `cublas64_13.dll`, and `cublasLt64_13.dll` sit beside `llama-server.exe`. |

The launcher directly starts Strata's bundled Python, control server, and versioned CUDA engine, so the Strata desktop application isn't needed. The control and engine come from Strata release **v0.2.23**, component version **0.1.70**. The engine manifest lists `sm_75`, `sm_86`, `sm_89`, and `sm_120`. [Strata v0.2.23 release](https://github.com/Niko1221/Strata/releases/tag/v0.2.23)

**Why these engine versions.** On 2026-11-30 the source PC moved to these engines, and all profile/context combinations passed through the rebuilt GUI. The supplied `Profile.cs` already points at the new engine paths. Details and logs are in `benchmarks\engine-update-2026-11-30\NOTES.md`. NInfer was dropped with the Q3 profile on 2026-12-01; a PC that already has it can delete `engines\ninfer-*` and `models\ninfer\`.

### 3. Download the model files

Use the pinned URLs below. Gyro-S v2 has the same filename and byte count as the v1 file used in our benchmarks, so verify its SHA-256. Use a resumable download and retain partial data across network interruptions. The artifact belongs at its final path only after its checksum matches.

| Download | Laboratory path | Bytes | SHA-256 |
|---|---|---:|---|
| [Inkling Q4 GGUF](https://huggingface.co/unsloth/Inkling-2-Mini-GGUF/resolve/8078d149286eec7193795413b9e0643da6d11fa1/Inkling-2-Mini-UD-Q4_K_XL.gguf) | `models\inkling-mainline\Inkling-2-Mini-UD-Q4_K_XL.gguf` | 17629760736 | `e64276656f072e9b2197a61723667cbdb71da66a716ffd966e572c21088f3cd3` |
| [Caveling Q4_K_M GGUF](https://huggingface.co/caveman-so/caveling-2-mini-GGUF/resolve/ec4b4b4114cf8375abc1cf42d6c41971b778e2ba/Caveling-2-Mini-Q4_K_M.gguf) | `models\caveling\Caveling-2-Mini-Q4_K_M.gguf` | 18398579616 | `aab63d16dac44b32f57d53aa1982e9f18f130b88b992c10539f24feee87cd254` |
| [Caveling DSpark drafter](https://huggingface.co/caveman-so/caveling-2-mini-GGUF/resolve/ec4b4b4114cf8375abc1cf42d6c41971b778e2ba/dspark-Caveling-2-Mini-Q8_0.gguf) (needed only where `caveling.dsparkDraft` is above 0) | `models\caveling\dspark-Caveling-2-Mini-Q8_0.gguf` | 404128928 | `a042ef0a944da93159ca28a31537098a80421e26dff6de577598bec08182ea87` |
| [Qwen4 35B-A3B UD-IQ4_XS, part 1 (model + MTP)](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/85a51187d937d87d799be9a10fa30732ee31432c/UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf) | `models\qwen4\UD-IQ4_XS\Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf` | 20516282464 | `513d029c8c267ee07c9d6742dd9958629bb73d4046604524ce3a6734b813120c` |
| [Qwen4 35B-A3B UD-IQ4_XS, part 2 (engram)](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/85a51187d937d87d799be9a10fa30732ee31432c/UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00002-of-00002.gguf) | `models\qwen4\UD-IQ4_XS\Qwen4-35B-A3B-UD-IQ4_XS-00002-of-00002.gguf` | 11520258240 | `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4` |
| [Qwen4 vision projector, BF16](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/85a51187d937d87d799be9a10fa30732ee31432c/mmproj-BF16.gguf) | `models\qwen4\mmproj-BF16.gguf` | 902822144 | `db3ccef727493272bd338ca87a3e186caaf5fe442118de1c561f7e07ac15a70e` |
| [Qwen Gyro-S v1 GGUF](https://huggingface.co/agentionai/Qwen3.8-Flash-Next-Gyro-GGUF/resolve/bdd066936a3a6d1b4fc9376bd526599043908a9a/Qwen3.8-Flash-Next-Gyro-S-TQ1_0.gguf) | `models\gyro-Gyro-S\Qwen3.8-Flash-Next-Gyro-S-TQ1_0.gguf` | 58487015808 | `c6ea1b08ca312f99095b27588ba35976b53f948268e7f91e7761926aa01d9c87` |
| [Ternary Bonsai 2.5 27B Q2_0 with MTP](https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF/resolve/28a7093cc25bc151cc2b284c5570f12ce343fdcf/Ternary-Bonsai-2.5-27B-Q2_0-mtp.gguf) | `models\bonsai-2.5\Ternary-Bonsai-2.5-27B-Q2_0-mtp.gguf` (4070 Ti SUPER) | 7912178944 | `b0f83de8481c3200c529aef5fb495dbfedf2a4a3f017f7a3ea0a69c67be1d306` |
| [Ternary Bonsai 2.5 27B vision projector, BF16](https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF/resolve/28a7093cc25bc151cc2b284c5570f12ce343fdcf/Ternary-Bonsai-2.5-27B-mmproj-BF16.gguf) | `models\bonsai-2.5\Ternary-Bonsai-2.5-27B-mmproj-BF16.gguf` (4070 Ti SUPER) | 931145856 | `e287342d92332fa3577ed1d42e921dac9370c08da58ba9337fa450f6cc76cfd7` |
| [Ternary Bonsai 2.5 27B PTQ1_0 with MTP](https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF/resolve/28a7093cc25bc151cc2b284c5570f12ce343fdcf/Ternary-Bonsai-2.5-27B-PTQ1_0-mtp.gguf) | `models\bonsai-2.5\Ternary-Bonsai-2.5-27B-PTQ1_0-mtp.gguf` (3060) | 6232818944 | `e0fc5f3d47b9c926d52677d303b19df356a2376614b3e1cb9973865fc04ca431` |
| [Ternary Bonsai 2.5 27B vision projector, Q8_0](https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF/resolve/28a7093cc25bc151cc2b284c5570f12ce343fdcf/Ternary-Bonsai-2.5-27B-mmproj-Q8_0.gguf) | `models\bonsai-2.5\Ternary-Bonsai-2.5-27B-mmproj-Q8_0.gguf` (3060) | 629246976 | `6807ede61d570bb86ba34b756a0fa109edc33668604de867c6ea6d8f1d631903` |

Example for the Caveling model. Use the other rows' paths, URLs, and hashes for their downloads. Re-run the example after an interruption to resume the `.part` file.

```powershell
$lab = 'F:\InferenceLab' # Replace with the target lab path if needed.
$path = Join-Path $lab 'models\caveling\Caveling-2-Mini-Q4_K_M.gguf'
$url = 'https://huggingface.co/caveman-so/caveling-2-mini-GGUF/resolve/ec4b4b4114cf8375abc1cf42d6c41971b778e2ba/Caveling-2-Mini-Q4_K_M.gguf'
$sha256 = 'aab63d16dac44b32f57d53aa1982e9f18f130b88b992c10539f24feee87cd254'
$null = New-Item -ItemType Directory -Path (Split-Path -Parent $path) -Force
if (-not (Test-Path -LiteralPath $path)) {
    $part = "$path.part"
    curl.exe --fail --location --continue-at - --retry 5 --output $part $url
    if ($LASTEXITCODE -ne 0) { throw "Download interrupted. Resume $part." }
    if ((Get-FileHash -LiteralPath $part).Hash -ne $sha256) { throw "SHA-256 mismatch for $part." }
    Move-Item -LiteralPath $part -Destination $path
}
if ((Get-FileHash -LiteralPath $path).Hash -ne $sha256) { throw "SHA-256 mismatch for $path." }
```

### 4. Generate the Gyro-S and DFlash2 packs on the target

Use the installed Strata **0.1.70** tools. On the source PC, packs made with 0.1.67 load unchanged under 0.1.70. Gyro's `--experts-bin` allows the engine to use the SSD tier on a 32 GB machine. The pack tool also exports the tokenizer and chat template. Use a fresh output folder or verify a completed existing pack before repeating the conversion. The official DFlash2 fetch command downloads and verifies its stock weights and makes the engine packs. The converted `selq4` pack is the one our launcher expects. [Gyro pack layout](https://github.com/Niko1221/Strata/blob/main/docs/GYRO.md)

```powershell
$lab = 'F:\InferenceLab' # Use the target lab path.
$control = Join-Path $env:LOCALAPPDATA 'Strata\components\control\0.1.70'
$python = Join-Path $control 'python\python.exe'
$gyro = Join-Path $lab 'models\gyro-Gyro-S\Qwen3.8-Flash-Next-Gyro-S-TQ1_0.gguf'
$pack = Join-Path $lab 'packs\gyro-gyro-s'
& $python (Join-Path $control 'tools\iq_pack.py') --gguf $gyro --out $pack --compat-bf16 --experts-bin
if ($LASTEXITCODE -ne 0) { throw 'Gyro pack preparation failed.' }

& (Join-Path $control 'bin\strata.cmd') drafting fetch --data-dir $lab --family gyro --model Gyro-S --mode dflash2
if ($LASTEXITCODE -ne 0) { throw 'DFlash2 download or preparation failed.' }
$draft = Join-Path $lab 'dflash2\qwen3.8-flash-next-dflash2.q4_0-selq4.pack'
if (-not (Test-Path -LiteralPath $draft)) {
    Push-Location $control
    try {
        & $python -c 'import sys; from strata_control import drafting_fetch as f; f.ensure(sys.argv[1]); assert f.convert_selector(sys.argv[1]) is not None' $lab
        if ($LASTEXITCODE -ne 0) { throw 'DFlash2 Q4 selector pack conversion failed.' }
    } finally {
        Pop-Location
    }
}
$draftHash = '4a42b98220ea7880664002c8edda1563aecbae754b762a2e2f31b2b91ee93ecd'
if ((Get-FileHash -LiteralPath $draft).Hash -ne $draftHash) { throw 'DFlash2 package checksum mismatch.' }
```

Confirm `packs\gyro-gyro-s` now contains `tokenizer\vocab.json`, `index.txt`, `native_experts.txt`, `experts.bin`, and `dense.bin`. On the source, `experts.bin` was 25,794,969,600 bytes with SHA-256 `4e92b2d6cc3f93ff871707a9fa1cf68d3afe8540729be98ceeaf8975d7c0f9e2`, and `dense.bin` was 1,538,035,200 bytes with SHA-256 `23f06527ca2ebd2dc44d25b61f48d7c259e891719e28b9f59a60a4098d65b5c5`. Check regenerated files against those references and report any differences. Use the run log to confirm Strata starts with the expected DFlash2 file.

## Build and validate the launcher

1. Check that the engine folders in `Profile.cs` match what you installed. The supplied copy expects `unsloth-b12827-mix-034de92` (Inkling and Caveling), `unsloth-b12966-mix-e49c75f` (Qwen4), Strata `0.1.70`, and `prism-b12232-f702476`. Then publish the launcher using the PowerShell block below. Put the new `InferenceLab.exe` at the lab root.
2. Confirm `nvidia-smi` reports the RTX 3060 with 12 GB and compute capability 8.6. Check the idle VRAM and system RAM. Close any locally running inference server that the user wants stopped. Ports 8080 and 18181 should have no listener at baseline.
3. Start the rebuilt GUI. Try **Inkling Q4 / 64K / Low** first. Wait for **Ready**, inspect `/v1/models`, and run a short completion. Verify the CUDA backend and effective context in the engine log.
4. Click **Stop & unload** and confirm the listening port clears, the engine process exits, and VRAM returns close to baseline. Repeat for **Caveling Q4 / 64K / Low** and **Qwen Gyro-S / 64K / Off**. Check Unsloth's actual placement and KV type in its logs. Check Strata's generated config and `engine.log` for the selected local DFlash2 pack, `k8v4`, the resident KV window, and SSD expert reads. Test **Open chat** on Q4 and Gyro-S.
   Then test **Bonsai / 64K / Off**. Send one text request and one image request (a `data:image/png;base64,...` `image_url` part), and check `draft acceptance` in its log. Test **Open chat** on Bonsai as well.
   Then test **Qwen4 / 64K / Default**. The status shows "Warming up…" for about 10 s before **Ready**. Send one text and one image request, and note the `moe cache auto:` line in the engine log (how much of the expert cache fit on the GPU).
5. Repeat all five at **128K**, including a request that actually fills most of the window and leaves room for generated tokens. Verify that the effective window was preserved. Exercise Medium and High launch settings and confirm Off is offered only for Qwen, Qwen4 and Bonsai and Max only for Inkling and Caveling. `benchmarks\caveling-2026-12-01\test-caveling.ps1` times Caveling against Inkling Q4 through the launcher. Test closing the window with an engine running and stopping while another is starting. Leave the engines unloaded when finished.
6. Save local measurements and any tuning decisions to the target lab. Record model hash/version, exact launch settings, actual prompt and completion token counts, cached prefix tokens, prefill tok/s, time to first token, decode tok/s, peak VRAM and process RAM, and any significant SSD reads. Use the same code/prose workloads and thinking level for comparisons. Measure a fresh prompt separately from a cached follow-up. For a close comparison, ask for a beginner's guide to amateur astronomy as the prose prompt and a Python function that merges overlapping or touching intervals with assertions as the code prompt. Use about 57–59K prompt tokens at the 64K setting and 114–118K at the 128K setting, checking each tokenizer.
7. Optional quality test: give each profile the prompt in `benchmarks\prompts\falling-sand-prompt.md` (build a single-file falling-sand simulator) and score the resulting `index.html` with the 100-point checklist in that file. Use the same thinking level for every profile and record the completion tokens and whether output hit the cap.

PowerShell smoke request, run after the GUI shows **Ready**.

```powershell
nvidia-smi --query-gpu=name,compute_cap,memory.total,memory.used,driver_version --format=csv
$base = 'http://127.0.0.1:8080/v1'
$modelId = (Invoke-RestMethod "$base/models").data[0].id
$body = @{
    model = $modelId
    messages = @(@{ role = 'user'; content = 'What is 17 times 19? Give the number and one short sentence.' })
    temperature = 0
    max_tokens = 256
    stream = $false
} | ConvertTo-Json -Depth 6
$result = Invoke-RestMethod "$base/chat/completions" -Method Post -ContentType application/json -Body $body -TimeoutSec 180
$result.choices[0].message
$result.usage
```

After unloading, `Get-NetTCPConnection -LocalPort 8080,18181 -State Listen -ErrorAction SilentlyContinue` should return no listener (8080 is the launcher's pass-through, 18181 the engine). Compare `nvidia-smi` with the idle reading.

Publish the framework-dependent single-file GUI after adjusting any engine paths. For later updates, retain the previous working executable before replacing it.

```powershell
$lab = 'F:\InferenceLab' # Use the actual target lab path.
$project = Join-Path $lab 'runscript\InferenceLab.Gui\InferenceLab.csproj'
$stage = Join-Path $lab 'runscript\InferenceLab.Gui\bin\target-publish'
dotnet publish $project -c Release -r win-x64 --self-contained false -p:PublishSingleFile=true -p:DebugType=None -o $stage
if ($LASTEXITCODE -ne 0) { throw 'Launcher build failed.' }
Copy-Item -LiteralPath (Join-Path $stage 'InferenceLab.exe') -Destination (Join-Path $lab 'InferenceLab.exe')
```

## Bringing the RTX 3060 PC up to date (2026-12-04)

The 3060 was last set up from the 2026-11-25 guide. Since then the lab gained Caveling (replacing NInfer Q3), Bonsai's 3060 tuning (already measured there), Qwen4 35B-A3B, the request Monitor with its Runs history, and the docked layout. Do these steps in order. Skip any that are already done.

1. **Get the source.** In the 3060's clone, run `git fetch --prune` then `git pull`. `main` is the only branch. If the 3060 has local edits to `systems.json` and git reports a conflict, keep the 3060's measured values in the RTX 3060 block.
2. **Engines.** Download and check **Unsloth b12827** (Inkling, Caveling) and **Unsloth b12966** (Qwen4) from the table in step 2 above, plus Strata **0.1.70** and **PrismML b12232** if they aren't there yet. On the 3060, Unsloth needed `cublas64_13.dll` and `cublasLt64_13.dll` beside `llama-server.exe` because that PC has no CUDA Toolkit. Copy them into **each** new Unsloth folder from Strata's CUDA 13 engine folder (`%LOCALAPPDATA%\Strata\components\engine\0.1.70-windows-x86_64-cuda-cuda13\`) or from the older `engines\unsloth-b12675-*` folder where they were copied before. Without them the engine starts on the CPU only; the log then has no `CUDA0` lines.
3. **Models.** Caveling (18.4 GB) and the three Qwen4 files (20.5 GB + 11.5 GB + 0.9 GB, about 33 GB) from the table in step 3 above. Use that table's PowerShell example once per file, changing `$path`, `$url` and `$sha256`. `benchmarks\qwen4-2026-12-04\download.ps1` also works and is faster (eight connections through `fetch.py`), but it has `$lab = 'F:\InferenceLab'` hard-coded and also downloads mainline llama.cpp and the `UD-Q4_K_XL` quant (36 GB with its own engram), which the launcher doesn't use. Edit `$lab` and delete those parts before running it. Qwen4's part 2 (the n-gram engram) is read from the SSD while generating, so keep `models\qwen4` on the fastest NVMe drive.
4. **Rebuild the launcher** with the `dotnet publish` block under [Build and validate the launcher](#build-and-validate-the-launcher), and keep the old `InferenceLab.exe` as a backup. The new build opens at 1,400 × 957 with the Monitor docked; on a smaller screen it is capped to the screen, and **Pop out** moves the Monitor into its own window.
5. **Validate** with steps 2–5 of that section: all five profiles, 64K and 128K, and 256K for Qwen4 (the 256K entry should be greyed out for the other four). The launcher should select the **RTX 3060 (12 GB)** preset by itself.
6. **Measure Qwen4** (below) and record the results in `benchmarks\RTX3060-RESULTS.md`.
7. **Commit and push** the 3060's results (the summary and engine logs, not models or engines) so the 4070 Ti SUPER side can set the 3060 defaults from them.

### Qwen4 on the RTX 3060

Nothing about Qwen4 has been measured on the 3060 yet; its preset copies the 4070 Ti SUPER's settings: `UD-IQ4_XS`, f16 KV at 64K and 128K, `q8_0` at 256K (`kvType256k`; f16 on the 4070 Ti SUPER), `moeCacheMib` `auto`, `mtpDraft` 0, `mmproj-BF16.gguf`, `warmUpTokens` 256.

How the model uses memory, which decides what fits in 12 GB:

- Qwen4 35B-A3B is a mixture of experts with about 3B active parameters per token. `--fit on` keeps the attention, the shared weights and the KV cache on the GPU and leaves the routed experts in system RAM. `--moe-cache-mib auto` then turns the VRAM that is left into a cache of the most used experts. On the 4070 Ti SUPER that cache is 7,610 MiB at 64K (log line: `moe cache auto: all routed experts in host RAM, cache 7610 MiB (margin 1877 MiB)`), and decode runs at about 90 tok/s. On 12 GB expect a cache of roughly 3–4 GB and a lower speed; the size of that cache is the main number to record.
- Only 10 of the 40 layers keep a KV cache (the other 30 are Gated DeltaNet layers with a fixed-size state), so long context is cheap for this model: roughly 20 KB per token at f16. That is an estimate from the architecture, about **2.6 GB at 128K and 5.2 GB at 256K with f16 KV, half that with `q8_0`**. Every GB of KV comes out of the expert cache, so a longer context lowers decode speed rather than failing outright.
- The 11.5 GB engram (part 2) is never loaded into VRAM; the engine reads it from the SSD on demand. Don't add `-ot` overrides for it: any tensor override makes `--fit` abort.
- With 32 GB of RAM the routed experts (most of part 1's 20.5 GB) and the OS fit, but close other large programs while testing.

Checks through the launcher, RTX 3060 preset, Default thinking:

1. **Qwen4 / 64K**: after **Ready**, open **View logs** and find the `moe cache auto:` line in the engine log. Send a coding prompt of a few hundred tokens and a 1,000-token answer, and read decode tok/s from the Monitor (Last request). Note peak VRAM and engine RAM.
2. **Warm-up**: the first request after **Ready** should already run at full speed. If it is clearly slower than the second (it was about 35 tok/s rising to 90 on the 4070 Ti SUPER before the warm-up was added), raise `warmUpTokens` in the RTX 3060 block of `systems.json` to 512 and check again.
3. **Qwen4 / 128K**: the same checks. If the expert cache drops below about 2 GB or decode falls by more than a third against 64K, set `"kvType128k": "q8_0"` in the RTX 3060 `qwen4` block and retest. `q8_0` KV costs no accuracy: on the 4070 Ti SUPER it found all eight facts at ~120K and ~240K, the same as f16.
4. **MTP**: set `"mtpDraft": 1` and compare decode. On the 4070 Ti SUPER, MTP was slower once the MoE cache was on, but with a small cache on the 3060 it might win. Put it back to 0 if it doesn't.
5. **Qwen4 / 256K** (the 256K entry is enabled only for Qwen4): the same checks with the preset's `q8_0` KV. On the 4070 Ti SUPER the first request after the warm-up ran at about 41-45 tok/s and later ones at 57-63, with a 4 GB expert cache; expect much less on the 3060. A full 240K-token prompt takes about 7.5 minutes to read on the 4070 Ti SUPER.
6. **Projector on the CPU**: if VRAM is short, `"extraArgs": ["--no-mmproj-offload"]` frees about 0.9 GB for the expert cache; image requests get slower. Try it at 128K.
7. Optional, through the launcher: `benchmarks\qwen4-2026-12-04\test-launcher.ps1 -Only qwen4` runs the coding comparison used on the 4070 Ti SUPER, and `run_qwen4.py unsloth:iq4xs:moe:64` runs the engine sweep outside the launcher. `run_qwen4.py` finds the lab from its own folder; `test-launcher.ps1` starts `F:\InferenceLab\InferenceLab.exe`, so change that path (line 27) if the 3060's lab is elsewhere.

### Testing 128K to 512K context on the 3060 (manual)

The launcher offers 64K, 128K and, for Qwen4, 256K. This manual test is still the quickest way to compare KV types and 512K side by side. Close the launcher (or **Stop & unload**) first. This starts Qwen4 with the launcher's arguments on port 18090 for each case, sends three 1,024-token coding requests (the first one doubles as warm-up), and records decode speed, VRAM and the expert cache. Each case takes 2–4 minutes. A case that doesn't fit fails on its own line and the next one runs. (The block was syntax-checked but not run on the 4070 Ti SUPER; if a case fails, its `.log` says why.)

```powershell
$lab = 'F:\InferenceLab' # Change to the 3060's lab root.
$exe = Join-Path $lab 'engines\unsloth-b12966-mix-e49c75f\llama-server.exe'
$model = Join-Path $lab 'models\qwen4\UD-IQ4_XS\Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf'
$mmproj = Join-Path $lab 'models\qwen4\mmproj-BF16.gguf'
$out = Join-Path $lab 'benchmarks\qwen4-ctx-3060'
$null = New-Item -ItemType Directory -Force $out
$body = @{ messages = @(@{ role = 'user'; content = 'Write a C ring buffer for an STM32 UART receive interrupt, with comments and a short usage example.' }); max_tokens = 1024; seed = 7 } | ConvertTo-Json -Depth 5
foreach ($case in '65536 f16', '131072 f16', '131072 q8_0', '262144 q8_0', '262144 f16', '524288 q8_0') {
    $ctx, $kv = $case -split ' '
    $log = Join-Path $out "ctx$ctx-$kv.log"
    $engineArgs = @('--model', "`"$model`"", '--mmproj', "`"$mmproj`"", '--alias', 'qwen4-35b-a3b', '--ctx-size', $ctx, '--parallel', '1',
        '--fit', 'on', '--fit-target', '768', '--moe-cache-mib', 'auto', '--flash-attn', 'on', '--cache-type-k', $kv, '--cache-type-v', $kv,
        '--cache-ram', '0', '--jinja', '--spec-type', 'none', '--temp', '1.0', '--top-p', '0.95', '--top-k', '20', '--min-p', '0',
        '--no-reasoning-preserve', '--host', '127.0.0.1', '--port', '18090')
    $p = Start-Process $exe -ArgumentList $engineArgs -PassThru -WindowStyle Hidden -RedirectStandardError $log -RedirectStandardOutput "$log.out"
    try {
        $sw = [Diagnostics.Stopwatch]::StartNew()
        while ($true) {
            if ($p.HasExited) { throw "engine exited with $($p.ExitCode); see $log" }
            if ($sw.Elapsed.TotalMinutes -gt 10) { throw 'engine did not start in 10 minutes' }
            try { $null = Invoke-RestMethod 'http://127.0.0.1:18090/v1/models' -TimeoutSec 3; break } catch { Start-Sleep 1 }
        }
        $speeds = foreach ($i in 1..3) {
            (Invoke-RestMethod 'http://127.0.0.1:18090/v1/chat/completions' -Method Post -ContentType application/json -Body $body -TimeoutSec 900).timings.predicted_per_second
        }
        $vram = (nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits).Trim()
        $cache = (Select-String -LiteralPath $log -Pattern 'moe cache' | Select-Object -First 1).Line
        '{0,-12} decode {1} tok/s  VRAM {2} MiB  {3}' -f $case, (($speeds | ForEach-Object { '{0:N1}' -f $_ }) -join ' / '), $vram, $cache |
            Tee-Object -Append -FilePath (Join-Path $out 'summary.txt')
    } catch {
        "$case FAILED: $_" | Tee-Object -Append -FilePath (Join-Path $out 'summary.txt')
    } finally {
        Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
        Start-Sleep 5
    }
}
```

Judge each case by the second and third speeds (the first includes warm-up). Commit `benchmarks\qwen4-ctx-3060\` (the summary and the logs) and push it. With those numbers and the long-context result from the 4070 Ti SUPER (perfect recall at 240K with f16 and `q8_0`), set the 3060's KV types: the **256K** option (Qwen4 only) and the **InferenceLab 256K** Pi provider were added on 2026-12-05, and the RTX 3060 preset starts with `q8_0` at 256K and f16 below. If 256K with `q8_0` leaves the expert cache under about 1 GB or decodes below about 15 tok/s, 256K isn't worth using on the 3060; if 128K is much slower than 64K, set `kvType128k` to `q8_0` too.

### Qwen4 results from the 4070 Ti SUPER (2026-12-05)

Finished; scripts, results and notes are in the three folders below. They decide the Qwen4 defaults on both PCs.

- **Accuracy** (`benchmarks\qwen4-accuracy-2026-12-04\NOTES.md`): 60 LiveCodeBench problems, 22 embedded-C tasks compiled with `arm-none-eabi-gcc`, and 36 FreeCAD/KiCad tool-calling episodes against mock MCP servers. The launcher's settings (IQ4_XS, Default thinking, no cap, no `--reasoning-preserve`) scored best at 81.4%. Low, High and `UD-Q4_K_XL` were 3–4 points lower (not significant); a 24K thinking cap lost 6 points; Off scored 62% and solved only 37% of medium coding problems, though it matched Default on tool calling. **No change.**
- **Speed** (`benchmarks\qwen4-speed-2026-12-04\NOTES.md`): thread count and P-core pinning made no difference beyond run-to-run noise, and `--moe-cache-mib auto` beat fixed sizes (a fixed 9,216 MiB dropped to 56 tok/s). **No change.** Decode with an empty context: 85 tok/s at 64K, 81 at 128K and 59 at 256K with f16 KV; 73 at 256K and 37 at 512K with `q8_0`.
- **Long context** (`benchmarks\qwen4-longctx-2026-12-04\NOTES.md`): all eight facts found in every repeat at ~120K and ~240K tokens, with f16 and with `q8_0` KV, so `q8_0` costs no accuracy. With the context full, f16 decodes faster (52 against 38 tok/s at 240K), so f16 stays the choice on the 16 GB card; on the 3060, 256K probably needs `q8_0` to fit.

## RTX 3060 tuning priorities

- **Caveling Q4**. Same settings and checks as Unsloth Q4 below; the file is 0.8 GB larger, so expect slightly more of it on the CPU. Compare it with Inkling Q4 using `test-caveling.ps1` (pass `-Only caveling` or `-Only inkling` to run one).
- **Qwen4 35B-A3B**. Not yet run on the 3060; the full checklist and a 128K–512K context test are under [Qwen4 on the RTX 3060](#qwen4-on-the-rtx-3060). Start with the RTX 4070 Ti SUPER settings: `--moe-cache-mib auto` picks the GPU expert cache from what the fit leaves, and the engram stays on the SSD. Check the log's MoE cache size and decode speed at 64K and 128K, then try `mtpDraft` 1 and, if VRAM is short, the projector on the CPU (`"extraArgs": ["--no-mmproj-offload"]`). `benchmarks\qwen4-2026-12-04\run_qwen4.py` runs the same sweep outside the launcher, and `test-launcher.ps1` beside it compares Qwen4, Caveling and Gyro-S through the launcher (`-Only qwen4` runs one). `download.ps1` there has the pinned downloads (it also fetches the Q4_K_XL quant, which was slower and isn't needed).
- **Unsloth Q4**. Keep `q4_0` for both K and V and let `--fit on` place the tensors. To test DSpark on the 3060, run `python run_q4.py plain:64 dspark3:64` in `benchmarks\inkling-q4-speed-2026-12-01\` and set the RTX 3060 preset's `dsparkDraft` to 3 in `systems.json` if the geometric mean improves. On 12 GB more of the model runs on the CPU. If the driver starts paging or allocation fails, increase the fit margin above 768 MiB or lower the microbatch before changing quant or context. Confirm the requested 128K was actually allocated.
- **Gyro-S**. Keep `k8v4`, the 32K resident KV window, and DFlash2 for the first pass. Gyro-S needs about 27.6 GB for weights across RAM and VRAM, with the large n-gram table on disk. The source already used a mix of GPU, RAM, and file-backed experts. Check available host RAM, cache sizes, SSD reads, and draft acceptance. **Done on the 3060:** the fixed 15 workers from the i9 caused severe contention on the 6-core Ryzen (0.7–1.0 tok/s, 25 s warm-up, a watchdog stall). Automatic sizing (5 workers) gave 18.5–19.5 tok/s with a 1.8 s warm-up, so the RTX 3060 preset leaves `--pool-workers` out. If DFlash2 falls back or fails during warm-up, inspect its selected pack and the log before testing another setting. [Gyro memory and benchmark notes](https://github.com/Niko1221/Strata/blob/main/docs/GYRO.md)
- **Bonsai 27B**. On the source it ran fully on the GPU, peaking at about 13.2 GB of total VRAM at 64K and 15.5–15.8 GB at 128K (desktop included). That's 7.9 GB of weights, 0.9 GB for the BF16 vision projector, and the `q8_0` KV cache. **Done on the 3060:** the RTX 3060 preset uses the `PTQ1_0-mtp` weights (6.2 GB), the `mmproj-Q8_0` projector, and `q4_0` KV at 128K. That keeps every layer on the GPU at about 11 GB peak. With `q8_0` at 128K, `--fit` spilled layers to the CPU and decode dropped to 9.4–12 tok/s. MTP acceptance there was 55–80%, matching the source.

Keep the same five profiles and both context choices in the GUI. If a combination fails on the target, capture its failure and test a reversible settings change. Record any unverified combination explicitly so it is clear what the user can expect.

## Performance reference

Source measurements below are on the 4070 Ti SUPER with 32 GB DDR5, using the earlier engines (Unsloth `b12675`, NInfer `2026-11-24.5`, Strata 0.1.67). Long-prompt throughput hasn't been re-measured on the new engines. The 64K and 128K values are decode tok/s for **prose / code**. The RTX 3060 columns were measured on 2026-11-25 and 2026-11-28 (Ryzen 5 3600, 32 GB DDR4-3200, PCIe 3.0), with the older engines and short prose/code prompts capped at 384 tokens. The last column is a 107–124K-token prompt at the 128K setting. Full detail is in `benchmarks\RTX3060-RESULTS.md`. Fresh long prompts can take much longer than decode rates suggest.

| Profile | 4070 Ti SUPER 64K | 4070 Ti SUPER 128K | RTX 3060 64K | RTX 3060 128K | RTX 3060 long prompt: prefill / decode |
|---|---:|---:|---:|---:|---:|
| Inkling Q3 + NInfer/DSpark (removed 2026-12-01) | 48.9 / 117.0 | 41.2 / 113.2 | 25.5 / 42.3 | 26.4 / 43.0 | 753 / 24.3 |
| Caveling Q4 + Unsloth CUDA | 2026-12-01, DSpark 3, Pi medium: 84.6 tok/s on code; same per-token speed as Inkling Q4 but 60–63% less thinking, so answers finished 1.6–1.7× sooner (`benchmarks\caveling-2026-12-01\NOTES.md`) | not yet measured | not yet measured | not yet measured | not yet measured |
| Qwen4 35B-A3B IQ4_XS + Unsloth CUDA, MoE cache | 91.6 / 89.8 (2026-12-04, `b12966`, 800 tokens at temp 1; 39K-token prompt: 90.3 decode, 783 reading). Through the launcher with Pi medium: 87.8 on code (`benchmarks\qwen4-2026-12-04\NOTES.md`) | 84.3 / 86.6 | not yet measured | not yet measured | not yet measured |
| Inkling Q4 + Unsloth CUDA | 52.8 / 53.5 (2026-12-01, `b12827`, temp 1: plain 60.8 / 61.3, DSpark 3 50.6 / 92.6) | 45.8 / 45.2 (2026-12-01 DSpark 3: 49.2 / 91.0) | 22.2 / 22.3 | 20.2 / 20.0 | 117 / 15.0 |
| Qwen Gyro-S + Strata/DFlash2 | 69.8 / 78.0 | 60.2 / 76.1 | 18.5 / 19.5 | 17.1 / 19.5 | 858 / 10.6 |
| Bonsai 2.5 27B + PrismML/MTP | Q2_0: not yet measured (short-prompt smoke 115–144) | Q2_0: not yet measured | PTQ1_0: 73.2 / 92.4 | PTQ1_0, `q4_0` KV: 73.4 / 94.0 | 394 / 50.9 |

On the 3060, peak VRAM stayed between 10.8 and 11.8 GB for every profile, and unloading returned it to the 0.5–0.65 GB idle level.

Q3's high source code speed was prompt-dependent, and the 128K code run hit its 512-token completion cap. Gyro-S is the least predictable estimate on the new machine because it depends on CPU and SSD work. Published RTX 3060 12 GB reference results put a different Inkling quant at 42.3 tok/s with NInfer and 24.0 tok/s with llama.cpp after 10K input. Strata reported 62.5 tok/s for Gyro-S in a different Ubuntu/MTP test. Those are reference points for a different workload and configuration. [NInfer measurements](https://github.com/iamwavecut/ninfer-all/blob/master/docs/inkling2.md) · [Strata measurements](https://github.com/Niko1221/Strata/blob/main/docs/GYRO.md)

Source evidence retained on the original PC for reference. The clean setup can proceed with the timings and profile settings above.

- `benchmarks\engine-update-2026-11-30\NOTES.md` covers the engine update, the NInfer pin bug, the GUI test matrix, the Bonsai smoke and image results, and the 2026-12-01 Max thinking test (`thinking-max.txt`), with the test scripts beside it.
- `benchmarks\qwen4-2026-12-04\` has the Qwen4 engine and flag sweep (Unsloth vs mainline llama.cpp, two quants, MoE cache, MTP, KV types, engram placement, vision projector), the downloader, and the launcher comparison with Caveling and Gyro-S.
- `benchmarks\caveling-2026-12-01\` compares Caveling Q4 with Inkling Q4 through the launcher and records why Caveling replaced Q3.
- `benchmarks\inkling-q4-speed-2026-12-01\` compares plain decoding, the DSpark drafter, and the MoE expert cache for Q4 on the 4070 Ti SUPER, with the launcher check (`gui-dspark.txt`).
- `benchmarks\pi-integration-2026-11-30\` holds the Pi config, the test scripts that drive the launcher and Pi together, and their results (tool use, image input, and `reasoning_effort` handling per model).
- `benchmarks\decode-64k-128k-2026-11-25\results.jsonl` has per-request timings and draft counters. The selected rows are `ninfer-dspark`, `unsloth-plain`, and `strata-0.70-32`. Per-run directories contain engine logs with actual settings and memory.
- `benchmarks\32k-2026-11-25\results.jsonl` covers the earlier 32K engine sweep. `benchmarks\kv-cache-2026-11-25\results.jsonl` and companion logs cover cache experiments, including TurboQuant `turbo3` and KIVI-style packing work. The GUI uses the cache modes listed in the profile table.
- The active lab was renamed from `F:\Strata` to `F:\InferenceLab`. Some old scripts, installations, and the user's PATH still mention `F:\Strata`. The earlier Qwen3.6 experiments, discarded Inkling SQ-10, and slow Maya run are outside this clean setup. Official Basalt v0.5.7 failed the GPU check on the source's Ada GPU because it requires a Blackwell main card. That release also excludes the Ampere 3060 as the main GPU. [Basalt platform requirements](https://github.com/jesdga95/basalt/blob/main/docs/platforms.md)

The target setup is complete when the launcher controls behave as described, all five profiles serve completions at both context settings (and Bonsai answers an image request), and **Stop & unload** reliably releases the engine, port, and GPU memory. If a hardware or runtime blocker remains, report the affected profile and context as pending. Give the user the path to the working target launcher and the target benchmark results.
