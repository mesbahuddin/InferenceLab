# InferenceLab handoff for the RTX 3060 PC

Updated 2026-11-30 for the engine update (Unsloth `b12827`, NInfer `2026-11-30.1`, Strata 0.1.70) and the new Ternary Bonsai 2.5 27B profile (PrismML llama.cpp `prism-b12232`). Merged the same day with the RTX 3060 PC's version from `github.com/mesbahuddin/InferenceLab` (target-system picker, per-GPU tuning, measured 3060 results). Use this guide to install and verify InferenceLab on the second PC. Updated 2026-12-01 with the Pi coding agent setup, the Inkling **Max** thinking level (24K budget), and the DSpark drafter for Inkling Q4 on the RTX 4070 Ti SUPER preset. Later on 2026-12-01 **Caveling 2 Mini · Q4** (an Inkling 2 Mini fine-tune that thinks about 40–60% less) replaced the NInfer Inkling Q3 profile, so NInfer is no longer needed. Updated 2026-12-04 with a fifth profile, **Qwen4 35B-A3B · IQ4_XS**, on Unsloth llama.cpp `b12966-mix-e49c75f` with the MoE expert cache (about 90 tok/s on the 4070 Ti SUPER; `benchmarks\qwen4-2026-12-04\NOTES.md`). Later on 2026-12-04 the Monitor docked beside the launcher, the system presets were named by GPU only, and this guide gained **[Bringing the RTX 3060 PC up to date (2026-12-04)](#bringing-the-rtx-3060-pc-up-to-date-2026-12-04)**: the step-by-step update for the 3060, the Qwen4 checks to run there, a manual test of 128K–512K context, and the Qwen4 accuracy, speed and long-context results from the 4070 Ti SUPER (finished 2026-12-05: keep the current Qwen4 settings; `q8_0` KV is safe for long context). On 2026-12-05 the launcher and Pi config gained a **256K** context option for Qwen4 only (f16 KV on the 4070 Ti SUPER, `q8_0` on the 3060). Later on 2026-12-05 two profiles were removed, **Caveling 2 Mini · Q4** and **Ternary Bonsai 2.5 · 27B**, so the launcher has three (Inkling 2 Mini · Q4, Qwen4 35B-A3B · IQ4_XS, Qwen 3.8 Flash-Next · Gyro-S) and PrismML llama.cpp is no longer needed. The same day Qwen4 moved from Unsloth llama.cpp to **Strata 0.2.26** (engine component 0.1.74) with the MTP drafter: 191 against 85 tok/s decode on the 4070 Ti SUPER at 64K, prompts read about 6x faster, no warm-up, and 44/50 Pi tasks passed against 36/50 (`benchmarks\qwen4-engines-2026-12-05\NOTES.md`, `benchmarks\qwen4-pi-2026-12-05\NOTES.md`). The Unsloth `b12966` settings are kept as a fallback (`"engine": "llama"`). On 2026-12-06 Inkling 2 Mini was tested on Strata too (strata-inkling 0.1.73) and **stays on Unsloth**: on a 16 GB card about 7 GB of its experts run on the CPU, and even with the K/V cache kept on the card Strata took about twice as long through Pi with no accuracy gain; Qwen4 on Strata is the model for Pi coding (`benchmarks\inkling-engines-2026-12-05\NOTES.md`). Later on 2026-12-06 the RTX 3060 PC was updated with **Qwen4 on Strata 0.2.26 + MTP** (plus the Unsloth `b12966` fallback), tuned with `"strataExtraArgs": ["--kv-grow", "--vram-reserve-mib", "256", "--no-coupled-draft"]` (**92–99 tok/s** at 64K, **95–107 tok/s** in Pi at 128K, **89–91 tok/s** at 256K, and **1.0–1.65K tok/s** prompt read when ≥18 GiB host RAM is free for the 16.25 GiB expert arena), and **Qwen 3.8 Flash-Next · Gyro-S** was hidden on the RTX 3060 preset via `"disabledProfiles": ["qwen-gyro"]`. `Profile.cs` was also fixed (`ResolveStrataPython`) so Qwen4 on Strata only requires Strata 0.1.70's bundled Python and not the unused 0.1.70 Gyro-S engine binary.

**Getting the files.** `main` on `github.com/mesbahuddin/InferenceLab` is current as of 2026-12-04 and holds this guide, `systems.json`, the launcher source, the Pi config, and the benchmark notes. On the 3060 PC, `git pull` is enough. `main` is the only branch: the ten feature branches (Pi, Inkling budgets, DSpark, the engine merge, the HANDOFF update and the three Monitor phases) were already in `main` and were deleted on 2026-12-01. On a clone that still lists them, run `git fetch --prune` to drop the stale `origin/...` names, then `git branch -d <name>` for any local copies (`git branch --merged main` lists them). `InferenceLab-Handoff.zip` carries the same guide, `systems.json`, launcher source, Pi config, Pi setup scripts (`set_budgets.py`, `setup-pi-desktop.ps1`), the Monitor test (`benchmarks\monitor-2026-12-01\`) and the Caveling test (`benchmarks\caveling-2026-12-01\`) for a PC without the repo; it may lag behind `main`, so prefer `git pull`. Neither includes engines or models; get those from steps 2 and 3.

> **Status of the RTX 3060 PC.** Updated on 2026-12-06 for a Qwen4-only setup at `C:\InferenceLab`: running the rebuilt launcher with **Qwen4 35B-A3B · IQ4_XS** on **Strata v0.2.26 (engine 0.1.74) + MTP** (with Unsloth `b12966` + CUDA 13.3 runtime DLLs kept as the `"llama"` fallback), tuned for 12 GB VRAM (`--kv-grow --vram-reserve-mib 256 --no-coupled-draft`), and validated through Pi at 128K (**95–107 tok/s** decode, **1.0–1.65K tok/s** prompt read). **Qwen 3.8 Flash-Next · Gyro-S** is disabled on the RTX 3060 preset (`disabledProfiles: ["qwen-gyro"]`). Earlier 2026-11-25/28 measurements remain in `benchmarks\RTX3060-RESULTS.md`.

> **Update 2026-12-08 (4070 Ti SUPER PC).** Qwen4 on Strata moved to release **v0.2.29**: engine **0.1.77** (`engines\strata-q4-lite-0.1.77-cuda13\`) started by the 0.2.29 server (`engines\strata-terminal-0.2.29\`), with the **1207 MTP drafter** (`models\qwen4\strata\mtp-rt-UD-IQ4_XS-1207\`, built from Unsloth's 7 Dec part 1, ~6% faster). A fourth profile, **Qwen4 35B-A3B · GSQ IQ3_XXS** (`qwen4-35b-gsq`), runs the GSQ-RCO IQ3_XXS weights on the same engine. Through the launcher: IQ4_XS loaded in 24 s and wrote at 203 tok/s, GSQ in 22 s at 234 tok/s. GSQ writes faster but scored 38/50 through Pi against 40-44 for IQ4_XS, so IQ4_XS stays the default (`benchmarks\qwen4-strata-0.2.29-2026-12-08\NOTES.md`). **RAM:** the 0.2.29 server asks the engine to keep a fifth of the RAM free on Windows, which on 32 GB pushed IQ4_XS's 16.25 GiB expert arena out of RAM and halved its speed in long sessions; `systems.json` now sets `"strataRamKeepGib": 0`. The arena still needs ~16.3 GiB free when the model starts, so close large apps first (the engine log says "not enough RAM for the expert arena" when it falls back). New `qwen4` keys: `strataMtpDrafter`, `gsqWeights`, `strataRamKeepGib`. The 3060 keeps working unchanged: the launcher falls back to `strata-terminal-0.2.26` and the highest `strata-q4-lite-*` engine it finds, `"strataMtpDrafter": ""` there selects the old `mtp-rt-UD-IQ4_XS`, and the GSQ profile is disabled until it's prepared.

## Requested end state

Set up the same **InferenceLab Windows launcher** on the target PC. It must list the same three model profiles (Qwen4 35B-A3B was added on 2026-12-04; Caveling and Ternary Bonsai 2.5 27B were removed on 2026-12-05), offer **64K and 128K** context, plus **256K for Qwen4 only** (added 2026-12-05 after the long-context test below passed with both KV types) and the **Thinking** selector, start one local engine at a time, and stop it and unload the model from the same window. Preserve the model variants and engines. Tune memory and worker settings only where the 12 GB card or the target CPU requires it, and record any changes and the measured results.

- **Source PC**: RTX 4070 Ti SUPER, 16 GB VRAM, Intel i9-14900KF, 32 GB DDR5-6600, Windows x64, NVIDIA driver 617.42. Active lab at `F:\InferenceLab`. This file lives at `F:\InferenceLab\HANDOFF.md`.
- **Target PC**: desktop RTX 3060 **12 GB**, Ampere `sm_86`, 32 GB DDR4. Confirm CPU, Windows version, RAM channels/speed, PCIe link, available RAM, driver, and NVMe space once there. The source PC’s CPU, RAM speed, drive letters, and Windows account name do not carry over. [RTX 3060 specifications](https://www.nvidia.com/en-us/geforce/graphics-cards/30-series/rtx-3060-3060ti/)
- Start with the handoff and launcher source only. All model weights, engine packages, and generated packs are acquired or built on the target PC.

## What the launcher does

Open `InferenceLab.exe` directly from the lab root. The launcher resolves the `models`, `engines`, `packs`, and `dflash2` directories beside the executable. Keep it at that root even if the target drive is different. Its API is `http://127.0.0.1:8080/v1`. **Open chat** opens the built-in web UI for every profile (Unsloth llama-server for Inkling, Strata's server for Gyro-S and Qwen4). Each launch writes logs under `%LOCALAPPDATA%\InferenceLab\Runs\<timestamp>-<profile>`. Strata (Gyro-S, and Qwen4 on its default engine) also writes that run's `strata.json` and `engine.log`.

**Target system** sits above the model list. At startup the launcher runs `nvidia-smi`, shows the detected GPU, and selects the matching preset: **RTX 3060 (12 GB)** or **RTX 4070 Ti SUPER (16 GB)**. The choice can be changed by hand while idle. Each preset holds the per-machine settings (KV types, fit margin, Gyro worker count, Qwen4's engine choice, extra arguments). They're read from `systems.json` beside `InferenceLab.exe`, and built-in defaults in `SystemProfile.cs` are used if the file is missing or invalid. Run folders are named `<timestamp>-<system>-<profile>`. Engine paths prefer the versions listed below; if a folder is missing the launcher uses the newest matching `engines\unsloth-*` folder instead.

**Using the models from Pi** (the `pi` coding agent). Copy `benchmarks\pi-integration-2026-11-30\pi-models.json` to `%USERPROFILE%\.pi\agent\models.json`, or merge its three providers into an existing file. It adds the **InferenceLab 64K** and **InferenceLab 128K** providers, each listing the three models (Inkling Q4, Qwen4, Gyro-S) at `http://127.0.0.1:8080/v1`, and **InferenceLab 256K** (added 2026-12-05), which lists only Qwen4 to match the launcher's Qwen4-only 256K option. Caveling and Bonsai were taken out of the config on 2026-12-05 with their profiles. Start the model in the launcher first, then pick the same model and context size in Pi's `/model`, or pass `--model inferencelab-64k/<id>`. Only the model that's running answers. **Start the launcher on Default and choose thinking in Pi** (`/thinking` or `--thinking`). For Inkling each Pi level also sends a per-request thinking budget, which overrides the launcher's: minimal 64 (Inkling only), low 2,048, medium 16,384, high 24,576. Medium was 8,192 until a real Pi task failed: asked to build a single-file app, Inkling Q4 drafted the code inside its thinking, hit the 8K budget mid-sentence, and ended the turn with no answer; on "resume" it started over, because earlier thinking isn't sent back. Both Inkling profiles now also pass a budget message (`--reasoning-budget-message` on Unsloth, `--thinking-budget-message` on NInfer, which was dropped later), so a model that reaches its budget writes its answer or tool call instead of stopping silently. Retest on 2026-12-01 (`benchmarks\pi-integration-2026-11-30\budget-finish.txt`): both engines answered after a forced 512-token cap, and in Pi the build hit the 16K budget three times and continued with a tool call each time. It still didn't finish: after 21 turns the 64K context filled (45.8K prompt + 15.6K output) and the last turn ended at `length`, because Pi only compacts when fewer than 16,384 tokens are free (its default `compaction.reserveTokens`). So also set `"compaction": { "reserveTokens": 32768 }` in `%USERPROFILE%\.pi\agent\settings.json`, matching the 32,768-token output limit, and run whole-app builds at 128K (the launcher's 128K plus Pi's **InferenceLab 128K** provider). The llama.cpp builds read the request field `thinking_budget_tokens`; the config also sends `thinking_budget`, which only NInfer read, and the engines ignore it. Inkling gets 32,768 output tokens in Pi so high fits. Inkling has no Off. Qwen honors Pi's effort directly. Qwen4 (`qwen4-35b-a3b`, added 2026-12-04, with image input) maps Pi's minimal and low to effort `low`, medium to `high` and high to `xhigh`, because its template rejects `medium`; it gets no per-request budget. `set_budgets.py` in the same folder rewrites an existing `models.json` with these budgets. On 2026-11-30 Pi 1.7.0 used the `read` tool correctly with all four models of that time (`benchmarks\pi-integration-2026-11-30\`). On 2026-12-05 Qwen4 on Strata passed 44 of 50 agentic Pi tasks against 36 of 50 on Unsloth `b12966`, in 44% of the time (`benchmarks\qwen4-pi-2026-12-05\NOTES.md`).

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
  - Inkling Q4, and Qwen4 on the `"llama"` fallback (llama-server `/slots`): KV cache in use against the context, whether the slot is busy, prompt tokens reused from the cache, and the drafting type. llama-server has no KV metrics on `/metrics`, even with `--metrics`, so the slot's tokens are what is shown.
  - Qwen Gyro-S, and Qwen4 on Strata (its default since 2026-12-05) (Strata `/metrics`): the last request's expert cache hit rate, PCIe share and disk reads, how many experts are cached on the GPU (24,576 for Gyro-S), and draft acceptance since load (DFlash2 for Gyro-S, MTP for Qwen4).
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

**Thinking** sets the launch default. The selector offers Default, Off, Low, Medium, High, and Max. Off is available for Qwen (Gyro-S) and Qwen4 only. Max is available for Inkling only. For Inkling the launcher passes a 64-token budget for Default and Low, 512 for Medium, 2,048 for High, and 24,576 with effort `high` for **Max**, always with the budget message "I have finished planning. Now I will write the complete response and tool calls." so a capped turn still ends in an answer. Use Max for hard coding and long reasoning. A public 12 GB RTX 3060 study (YouTube, "Best Inkling 2 Mini GGUF Quant for 12GB RTX 3060", 2026-11-30) solved 38/55 hard Python tasks at a 16K cap, 46 at 25K, and 49 at 48K, so ~25K is the sweet spot. The client's output limit must also allow it: the Pi config gives Inkling 32,768 output tokens. Keep temperature at the model card's 1.0; greedy (temperature 0) is what caused the long repetition loops in that author's earlier tests. Unsloth also receives explicit effort for non-default selections. Strata receives `none`, `low`, `medium`, or `high` for Gyro-S, with its own handling of the effort. Qwen4's mapping (on both engines) is in the profile table below.

The profile table shows the settings shared by both systems. Values that differ per system come from `systems.json`:

| Setting | RTX 3060 | RTX 4070 Ti SUPER | Why |
|---|---|---|---|
| Gyro-S (`qwen-gyro`) | disabled (`disabledProfiles: ["qwen-gyro"]`) | enabled, `--pool-workers 15` | Removed from the RTX 3060 model list on 2026-12-06 (Qwen4 on Strata is ~5× faster there). Earlier 3060 runs needed automatic worker sizing (5 workers) for 18.5–19.5 tok/s. |
| Inkling Q4 DSpark drafter (`dsparkDraft`) | off (`0`), not yet measured on the 3060 | 3 draft tokens | On the 4070 Ti SUPER, 3 drafts gave code +51% (61 → 93 tok/s), long-context code +18%, prose −17%, overall +14% at 64K and +11% at 128K (`benchmarks\inkling-q4-speed-2026-12-01\NOTES.md`). The 3060 already runs Q4 partly from system RAM, and the 0.5 GB drafter would push more experts off the GPU, so measure before turning it on there. |
| Qwen4 engine (`qwen4.engine`) | `strata` (measured 2026-12-06) | `strata` | On the 3060, Strata 0.2.26 + MTP decoded at 92–107 tok/s (with ≥18 GiB free RAM) against 22.9 tok/s for Unsloth `b12966` (64K). On the 4070 Ti SUPER it hit 191 against 85 tok/s. Set `"engine": "llama"` to fall back to Unsloth. |
| Qwen4 on Strata (`strataKv`, `strataMtp`, `strataVision`, `strataExtraArgs`) | `int8` KV, MTP on, vision on, `["--kv-grow", "--vram-reserve-mib", "256", "--no-coupled-draft"]` | `int8` KV, MTP on, vision on, no extra arguments | On 12 GB, `--kv-grow` + `--vram-reserve-mib 256` hands unused KV VRAM to the GPU expert cache (+468 slots at 64K → 4,315 slots / 6.85 GiB, +905 at 128K, +1,884 at 256K, 91–93% hit rate) and releases slots as context grows. `--no-coupled-draft` lifted 64K prose to 99.3 tok/s. Auto 5 workers beat 6/8/10; MTP `spec 3` beat MTP off by +29%. |
| Qwen4 on the `"llama"` fallback (`qwen4` block, kept unchanged) | `UD-IQ4_XS`, f16 KV (64K/128K), `q8_0` (256K), `moeCacheMib` `auto`, `mtpDraft` 0, `mmproj-BF16.gguf` | `UD-IQ4_XS`, f16 KV, `moeCacheMib` `auto`, `mtpDraft` 0, `mmproj-BF16.gguf` | Used only with `"engine": "llama"`. Measured on the 3060 at 64K on 2026-12-04: 5,463 MiB GPU MoE cache, 22.9 tok/s decode, 11,827 MiB VRAM. |

Supported chat or API fields can override the launch default. Benchmark each comparison with the same thinking setting and note requests that hit the generation cap.

## Profiles and exact source settings

| Launcher row | Exact model and engine | Engine settings that matter for reproducing the profile |
|---|---|---|
| **Inkling 2 Mini · Q4** | `Inkling-2-Mini-UD-Q4_K_XL.gguf` with Unsloth llama.cpp **`b12827-mix-034de92`** Windows x64 CUDA 13 portable (benchmarks below used `b12675-mix-d14fe45`) | `--fit on --fit-target 768 --flash-attn on --cache-type-k q4_0 --cache-type-v q4_0 --ubatch-size 128 --batch-size 512 --cache-ram 0 --jinja --no-reasoning-preserve`. Context via `--ctx-size`, one slot. Speculative decoding per system: `--spec-type none`, or with `dsparkDraft` above 0 `--spec-type draft-dspark --model-draft models\inkling-mainline\dspark-Inkling-2-Mini-Q8_0.gguf --n-gpu-layers-draft 99 --spec-draft-n-max <dsparkDraft>`. `--moe-cache-mib auto` was tested on 2026-12-01 and is left off: it didn't raise decode and cut prompt processing by a third. |
| **Qwen4 35B-A3B · IQ4_XS** (default engine: Strata, since 2026-12-05) | Our `UD-IQ4_XS` GGUF prepared for Strata in `models\qwen4\strata\` (trunk view, pack, tokenizer, expert profile and MTP drafter, made from part 1 by `strata_prep.py`, see [step 5](#5-prepare-qwen4-for-strata)), plus part 2 (the engram) and `models\qwen4\mmproj-BF16.gguf`, which Strata reads directly. Engine `engines\strata-q4-lite-0.1.77-cuda13\strata.exe` (Strata release **v0.2.29**, engine component **0.1.77**; 0.1.74 from v0.2.26 until 2026-12-08), started by Strata's server `engines\strata-terminal-0.2.29\serve\server.py` (the `terminal` folder of the v0.2.29 source; the launcher falls back to `strata-terminal-0.2.26`) on the Strata app's bundled Python, `%LOCALAPPDATA%\Strata\components\control\0.1.70\python\python.exe`. | The launcher writes a `strata.json` into the run folder. Engine flags: `--pack models\qwen4\strata\pack-UD-IQ4_XS --native models\qwen4\strata\trunk40-UD-IQ4_XS.gguf --native-dense-gguf models\qwen4\strata\trunk40-UD-IQ4_XS.gguf --ple-gguf <part 2 GGUF> --expert-profile models\qwen4\strata\expert-profile-40x256.bin --expert-cache auto --prefill 4096 --vram-reserve-mib 512 --kv int8 --spec 2 --max-context <ctx>`. With `strataMtp` the server adds `--mtp models\qwen4\strata\<strataMtpDrafter> --spec 3 --spec-min-p 0.5` (`mtp-rt-UD-IQ4_XS-1207` on the 4070 Ti SUPER), `strataRamKeepGib` goes to the engine as `STRATA_RAM_KEEP_GIB` (0.2.29 raises `--vram-reserve-mib` to 1280 on Windows), and with `strataVision` it adds `--vision` (`strata-vision.exe` reads pictures on the CPU with `mmproj-BF16.gguf`). Thinking: Default and Medium pass effort `high`, Low `low`, High `xhigh`, Off `off`; no Max. The launcher waits until Strata's `/health` reports `"loaded": true`; there is no warm-up request. Through the launcher on the 4070 Ti SUPER it loaded in 47 s at 64K, decoded at 174–188 tok/s, read an image correctly, and worked with Pi. |
| **Qwen4 35B-A3B · GSQ IQ3_XXS** (added 2026-12-08, Strata only) | `Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf` (15.5 GB, 8 Dec revision `44ffdcf`, sha256 `6c9edd5e…b033`) prepared by `benchmarks\qwen4-strata-0.2.29-2026-12-08\gsq_prep.py` into `models\qwen4\strata\trunk40-GSQ-IQ3_XXS-1208.gguf` and `pack-GSQ-IQ3_XXS-1208\` (`gsqWeights`). It has no MTP layer of its own and uses the IQ4_XS 1207 drafter; the PLE/engram table is IQ4_XS's part 2. Same engine and server as the row above. | Same flags and thinking levels as the IQ4_XS row with the GSQ trunk and pack; model id `qwen4-35b-a3b`, so Pi's providers work unchanged. More experts fit on the GPU (~7,500 against ~5,100), so it writes faster: 234 tok/s through the launcher, 218–231 in `sweep.py`. Through Pi it scored 38/50 and wrote ~25% more tokens than IQ4_XS. |
| **Qwen4 35B-A3B · IQ4_XS** on the `"llama"` fallback (`"engine": "llama"` in `systems.json`) | `Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf` (model + MTP head) plus `…-00002-of-00002.gguf` (the 11.5 GB n-gram engram, opened automatically) from `models\qwen4\UD-IQ4_XS\`, with `models\qwen4\mmproj-BF16.gguf`, on Unsloth llama.cpp **`b12966-mix-e49c75f`** Windows x64 CUDA 13 portable (the first Unsloth build with Qwen4; Inkling stays on `b12827`). This was Qwen4's engine from 2026-12-04 until the move to Strata on 2026-12-05. | `--mmproj <projector> --alias qwen4-35b-a3b --parallel 1 --fit on --fit-target 768 --moe-cache-mib auto --flash-attn on --cache-type-k f16 --cache-type-v f16 --cache-ram 0 --jinja --spec-type none --no-reasoning-preserve`. Sampling from the model card: thinking `--temp 1.0 --top-p 0.95 --top-k 20 --min-p 0`; Off uses `--reasoning off --temp 0.7 --top-p 0.8 --top-k 20 --min-p 0 --presence-penalty 1.5`. Thinking: Default leaves the template's `high`; Low passes effort `low`, Medium `high`, High `xhigh`; no Max. The model accepts only `xhigh`/`high`/`low`/`off` (a request with `medium` gets HTTP 400). Don't add `-ot` for the engram as Unsloth's guide suggests: any tensor override makes `--fit` abort, and the model overflowed VRAM (13 tok/s). `--lazy-mode` (default auto) already reads the engram from the SSD on demand. After load the launcher sends one warm-up request straight to the engine (a short coding prompt, `warmUpTokens` 256 tokens, shown as "Warming up…" for about 8–10 s): the engine sets each expert up on first use, and without it the first request read its prompt at ~27 tok/s and decoded from ~35 tok/s. Set `warmUpTokens` to 0 to skip it. |
| **Qwen 3.8 Flash-Next · Gyro-S** | `Qwen3.8-Flash-Next-Gyro-S-TQ1_0.gguf` with Strata CUDA engine and Python control **`0.1.70`** (release v0.2.23; benchmarks below used 0.1.67) | `--pack` points to the prepared Gyro pack. `--native` and `--ple-gguf` point to the same GGUF. `--expert-cache auto --prefill auto --kv k8v4 --resident-experts --prompt-cache-spread`, plus `--pool-workers` per system (see the table above), one slot. DFlash2 with `--spec 6 --draft-conf 0.70 --kv-resident 32768`. The launcher uses control and engine 0.1.70 and falls back to 0.1.67 if that's all that is installed. |

Exact construction, drive-independent paths, and the UI behavior live in `runscript\InferenceLab.Gui\Profile.cs`, `SystemProfile.cs` (presets and GPU detection), the lab-root `systems.json`, `MainWindow.xaml`, `MainWindow.xaml.cs`, `EngineSession.cs`, and `EngineProcess.cs`. The Monitor is `MonitorWindow.cs` (`MonitorView`, the Monitor's contents, and `MonitorWindow`, the window it pops out into), `LauncherSettings.cs` (the saved docked/window choice and the monitor-aware screen area), `HardwareMonitor.cs` (GPU and engine-job sampling), `RequestMonitor.cs` (the 8080 pass-through), `HttpStreamParser.cs` (HTTP framing), `RequestRecord.cs` (per-request figures), `RunHistory.cs` (reading run folders and CSV export), `RunsView.cs` (the Runs view), `EngineStats.cs` (the engine card), and `OverlayWindow.cs` (the overlay). `runscript\Run-Inference.ps1` is the earlier broad test menu. It has different presets and expects a Strata CLI for some cases. The three-profile GUI is the deliverable.

## Clean install on the RTX 3060 PC

Start with the handoff, `systems.json`, and the 17 WPF source/project files under `runscript\InferenceLab.Gui\`. `InferenceLab-Handoff.zip` contains them, plus `benchmarks\RTX3060-RESULTS.md` and the optional `benchmarks\prompts\falling-sand-prompt.md` workload. Extract to an InferenceLab folder on a fast internal SSD, then use it as the lab root. The target downloads its own engines and weights, generates the Gyro runtime packs locally, and builds `InferenceLab.exe` from the supplied source. Allow about **180 GiB free** for the installation and temporary archives. Expect roughly **112 GB of downloads** (the engine and model rows below, plus the DFlash2 weights), and about 21 GB more written by the Qwen4 preparation for Strata (estimate updated 2026-12-05 for the three profiles). Drive letters and Windows usernames can differ.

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
| [Strata v0.2.26 q4-lite engine 0.1.74, Windows CUDA 13](https://github.com/Niko1221/Strata/releases/download/v0.2.26/strata-q4-lite-0.1.74-windows-x86_64-cuda-cuda13.tar.gz) (590,268,886 bytes), for Qwen4 | `11ed1b77d2142d684bb708d76c8168f39290473fb99845c8091d799025c708dd` (from the release's `SHA256SUMS.txt`) | Extract with `tar -xzf` to `engines\strata-q4-lite-0.1.74-cuda13\`, with `strata.exe`, `strata-q4-lite.exe`, `strata-vision.exe`, `engine-component.json` and the cuBLAS DLLs directly inside. Its manifest lists `sm_75`, `sm_86`, `sm_89`, `sm_120` and a minimum NVIDIA driver of 580.65. |
| Strata v0.2.26 server source, for Qwen4 (no archive) | git tag `v0.2.26`, commit `119f81f` | `git clone --depth 1 --branch v0.2.26 https://github.com/Niko1221/Strata.git`, then copy its `terminal` folder to `engines\strata-terminal-0.2.26\`, so `engines\strata-terminal-0.2.26\serve\server.py` exists. The launcher runs that `server.py` with the 0.1.70 control's bundled Python (the row above). |
| [Strata v0.2.29 q4-lite engine 0.1.77, Windows CUDA 13](https://github.com/Niko1221/Strata/releases/download/v0.2.29/strata-q4-lite-0.1.77-windows-x86_64-cuda-cuda13.tar.gz) (694,765,674 bytes), for Qwen4 since 2026-12-08 | `01fadbf3d2e33d00c9a1be936c80a99563525a59e82b1d6fd6141341fc52b808` (from the release's `SHA256SUMS.txt`) | Extract with `tar -xzf` to `engines\strata-q4-lite-0.1.77-cuda13\`, with `strata.exe` and `strata-vision.exe` directly inside. |
| [Strata v0.2.29 source](https://github.com/Niko1221/Strata/archive/refs/tags/v0.2.29.tar.gz), for Qwen4's server | `ae410010d8eec6157e40fc097fb0c8194c828f21da46466521b3e0cdcf845cf8` (the tarball as downloaded on 2026-12-08, 53,735,048 bytes) | Copy its `terminal` folder to `engines\strata-terminal-0.2.29\`, so `engines\strata-terminal-0.2.29\serve\server.py` exists. |

The launcher directly starts Strata's bundled Python, control server, and versioned CUDA engine, so the Strata desktop application isn't needed. The control and engine come from Strata release **v0.2.23**, component version **0.1.70**. The engine manifest lists `sm_75`, `sm_86`, `sm_89`, and `sm_120`. [Strata v0.2.23 release](https://github.com/Niko1221/Strata/releases/tag/v0.2.23)

**Why these engine versions.** On 2026-11-30 the source PC moved to these engines, and all profile/context combinations passed through the rebuilt GUI. The supplied `Profile.cs` already points at the new engine paths. Details and logs are in `benchmarks\engine-update-2026-11-30\NOTES.md`. NInfer was dropped with the Q3 profile on 2026-12-01; a PC that already has it can delete `engines\ninfer-*` and `models\ninfer\`. PrismML llama.cpp, Caveling and Bonsai were dropped with their profiles on 2026-12-05; a PC that already has them can delete `engines\prism-*`, `models\caveling\` and `models\bonsai-2.5\`. Qwen4's move to Strata on 2026-12-05 (`benchmarks\qwen4-engines-2026-12-05\NOTES.md`) adds the Strata v0.2.26 engine and server rows; keep Unsloth `b12966` for the `"llama"` fallback.

### 3. Download the model files

Use the pinned URLs below. Gyro-S v2 has the same filename and byte count as the v1 file used in our benchmarks, so verify its SHA-256. Use a resumable download and retain partial data across network interruptions. The artifact belongs at its final path only after its checksum matches.

| Download | Laboratory path | Bytes | SHA-256 |
|---|---|---:|---|
| [Inkling Q4 GGUF](https://huggingface.co/unsloth/Inkling-2-Mini-GGUF/resolve/8078d149286eec7193795413b9e0643da6d11fa1/Inkling-2-Mini-UD-Q4_K_XL.gguf) | `models\inkling-mainline\Inkling-2-Mini-UD-Q4_K_XL.gguf` | 17629760736 | `e64276656f072e9b2197a61723667cbdb71da66a716ffd966e572c21088f3cd3` |
| [Qwen4 35B-A3B UD-IQ4_XS, part 1 (model + MTP)](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/85a51187d937d87d799be9a10fa30732ee31432c/UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf) | `models\qwen4\UD-IQ4_XS\Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf` | 20516282464 | `513d029c8c267ee07c9d6742dd9958629bb73d4046604524ce3a6734b813120c` |
| [Qwen4 35B-A3B UD-IQ4_XS, part 2 (engram)](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/85a51187d937d87d799be9a10fa30732ee31432c/UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00002-of-00002.gguf) | `models\qwen4\UD-IQ4_XS\Qwen4-35B-A3B-UD-IQ4_XS-00002-of-00002.gguf` | 11520258240 | `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4` |
| [Qwen4 vision projector, BF16](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/85a51187d937d87d799be9a10fa30732ee31432c/mmproj-BF16.gguf) | `models\qwen4\mmproj-BF16.gguf` | 902822144 | `db3ccef727493272bd338ca87a3e186caaf5fe442118de1c561f7e07ac15a70e` |
| [Qwen Gyro-S v1 GGUF](https://huggingface.co/agentionai/Qwen3.8-Flash-Next-Gyro-GGUF/resolve/bdd066936a3a6d1b4fc9376bd526599043908a9a/Qwen3.8-Flash-Next-Gyro-S-TQ1_0.gguf) | `models\gyro-Gyro-S\Qwen3.8-Flash-Next-Gyro-S-TQ1_0.gguf` | 58487015808 | `c6ea1b08ca312f99095b27588ba35976b53f948268e7f91e7761926aa01d9c87` |

All three Qwen4 files are needed on both engines: Strata reads part 2 and the projector directly, and the preparation in step 5 reads part 1.

Example for the Inkling Q4 model. Use the other rows' paths, URLs, and hashes for their downloads. Re-run the example after an interruption to resume the `.part` file.

```powershell
$lab = 'F:\InferenceLab' # Replace with the target lab path if needed.
$path = Join-Path $lab 'models\inkling-mainline\Inkling-2-Mini-UD-Q4_K_XL.gguf'
$url = 'https://huggingface.co/unsloth/Inkling-2-Mini-GGUF/resolve/8078d149286eec7193795413b9e0643da6d11fa1/Inkling-2-Mini-UD-Q4_K_XL.gguf'
$sha256 = 'e64276656f072e9b2197a61723667cbdb71da66a716ffd966e572c21088f3cd3'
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

### 5. Prepare Qwen4 for Strata

One time, about 21 GB written to `models\qwen4\strata\`. Needs the three Qwen4 files from step 3, the Strata server source in `engines\strata-terminal-0.2.26\` (step 2; the script takes its tools from there), and `benchmarks\qwen4-engines-2026-12-05\strata_prep.py` from the repo.

1. **Tokenizer files.** `models\qwen4\strata\tokenizer-hf\` must hold four files: `tokenizer.json` (13,305,274 bytes on the 4070 Ti SUPER PC, SHA-256 `acfb8b5f1aefe5b6705cb33f4bd82e0525efcd6c26658f26a15397696983262e`) from the Qwen4 Hugging Face repo, plus `chat_template.jinja`, `generation_config.json` and `tokenizer_config.json` from the Strata source's `terminal\tests\data\qwen4\` folder. The simple route is to copy `models\qwen4\strata\tokenizer-hf\` from the 4070 Ti SUPER PC.
2. **Run the preparation** from the lab root with Strata's Python:

   ```powershell
   & "$env:LOCALAPPDATA\Strata\components\control\0.1.70\python\python.exe" benchmarks\qwen4-engines-2026-12-05\strata_prep.py prep
   ```

   It splits a 19 GB trunk view from part 1 (`trunk40-UD-IQ4_XS.gguf`), packs it (`pack-UD-IQ4_XS\`), extracts the tokenizer (`tokenizer\`), writes a uniform expert profile (`expert-profile-40x256.bin`) and builds the MTP drafter from the GGUF's own MTP layer (`mtp-rt-UD-IQ4_XS\`). Each part is skipped if it already exists, so an interrupted run can be repeated; delete a half-written part first.
3. Confirm `models\qwen4\strata\` holds those five items. On the 4070 Ti SUPER PC `trunk40-UD-IQ4_XS.gguf` is 19,922,402,432 bytes and `expert-profile-40x256.bin` 81,944 bytes.

The `"llama"` fallback doesn't need this step.

## Build and validate the launcher

1. Check that the engine folders in `Profile.cs` match what you installed. The supplied copy expects `unsloth-b12827-mix-034de92` (Inkling), Strata `0.1.70` (Gyro-S, and its Python for Qwen4), `strata-q4-lite-0.1.77-cuda13` and `strata-terminal-0.2.29` (Qwen4; falls back to `strata-terminal-0.2.26` and any `strata-q4-lite-*`), and `unsloth-b12966-mix-e49c75f` (Qwen4's `"llama"` fallback). Then publish the launcher using the PowerShell block below. Put the new `InferenceLab.exe` at the lab root.
2. Confirm `nvidia-smi` reports the RTX 3060 with 12 GB and compute capability 8.6. Check the idle VRAM and system RAM. Close any locally running inference server that the user wants stopped. Ports 8080 and 18181 should have no listener at baseline.
3. Start the rebuilt GUI. Try **Inkling Q4 / 64K / Low** first. Wait for **Ready**, inspect `/v1/models`, and run a short completion. Verify the CUDA backend and effective context in the engine log.
4. Click **Stop & unload** and confirm the listening port clears, the engine process exits, and VRAM returns close to baseline. Repeat for **Qwen Gyro-S / 64K / Off**. Check Unsloth's actual placement and KV type in its logs. Check Strata's generated config and `engine.log` for the selected local DFlash2 pack, `k8v4`, the resident KV window, and SSD expert reads. Test **Open chat** on Q4 and Gyro-S.
   Then test **Qwen4 / 64K / Default** on Strata (the preset's default). There is no "Warming up…" step: **Ready** appears once Strata's `/health` reports `"loaded": true` (47 s at 64K on the 4070 Ti SUPER). Send one text request and one image request (a `data:image/png;base64,...` `image_url` part). Open the run folder (**View logs**): `strata.json` holds the settings the launcher passed (int8 KV, the MTP drafter, vision), and `engine.log` shows how the engine loaded, the expert cache it chose and any errors; the Monitor's engine card shows Strata `/metrics`. If Strata fails or is slow, set `"engine": "llama"` in the RTX 3060 `qwen4` block, restart, and repeat: the status then shows "Warming up…" for about 10 s, and the engine log's `moe cache auto:` line shows how much of the expert cache fit on the GPU.
5. Repeat all three at **128K**, including a request that actually fills most of the window and leaves room for generated tokens. Verify that the effective window was preserved. Exercise Medium and High launch settings and confirm Off is offered only for Qwen (Gyro-S) and Qwen4 and Max only for Inkling. Test closing the window with an engine running and stopping while another is starting. Leave the engines unloaded when finished.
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

The 3060 was last set up from the 2026-11-25 guide. Since then the lab dropped NInfer Q3, Caveling, Bonsai and PrismML (the last three on 2026-12-05), and gained Qwen4 35B-A3B (on Strata since 2026-12-05, with Unsloth `b12966` as the fallback), the request Monitor with its Runs history, and the docked layout. These steps were updated on 2026-12-05. Do them in order. Skip any that are already done.

1. **Get the source.** In the 3060's clone, run `git fetch --prune` then `git pull`. `main` is the only branch. If the 3060 has local edits to `systems.json` and git reports a conflict, keep the 3060's measured values in the RTX 3060 block.
2. **Engines.** Download and check **Unsloth b12827** (Inkling), the **Strata v0.2.26 q4-lite engine 0.1.74** (Qwen4) and **Unsloth b12966** (Qwen4's `"llama"` fallback) from the table in step 2 above, plus Strata **0.1.70** if it isn't there yet (Gyro-S, and its Python runs Qwen4's server). Clone the Strata source at tag `v0.2.26` and copy its `terminal` folder to `engines\strata-terminal-0.2.26\` (the server-source row of that table). PrismML is no longer used; `engines\prism-*`, `models\caveling\` and `models\bonsai-2.5\` can be deleted if present. On the 3060, Unsloth needed `cublas64_13.dll` and `cublasLt64_13.dll` beside `llama-server.exe` because that PC has no CUDA Toolkit. Copy them into **each** new Unsloth folder from Strata's CUDA 13 engine folder (`%LOCALAPPDATA%\Strata\components\engine\0.1.70-windows-x86_64-cuda-cuda13\`) or from the older `engines\unsloth-b12675-*` folder where they were copied before. Without them the engine starts on the CPU only; the log then has no `CUDA0` lines.
3. **Models.** The three Qwen4 files (20.5 GB + 11.5 GB + 0.9 GB, about 33 GB) from the table in step 3 above; both engines need all three. Use that table's PowerShell example once per file, changing `$path`, `$url` and `$sha256`. `benchmarks\qwen4-2026-12-04\download.ps1` also works and is faster (eight connections through `fetch.py`), but it has `$lab = 'F:\InferenceLab'` hard-coded and also downloads mainline llama.cpp and the `UD-Q4_K_XL` quant (36 GB with its own engram), which the launcher doesn't use. Edit `$lab` and delete those parts before running it. Qwen4's part 2 (the n-gram engram) is read from the SSD while generating, so keep `models\qwen4` on the fastest NVMe drive.
4. **Prepare Qwen4 for Strata** with [step 5 of the clean install](#5-prepare-qwen4-for-strata): copy `models\qwen4\strata\tokenizer-hf\` from the 4070 Ti SUPER PC, then run `strata_prep.py prep` (about 21 GB written to `models\qwen4\strata\`).
5. **Rebuild the launcher** with the `dotnet publish` block under [Build and validate the launcher](#build-and-validate-the-launcher), and keep the old `InferenceLab.exe` as a backup. The new build opens at 1,400 × 957 with the Monitor docked; on a smaller screen it is capped to the screen, and **Pop out** moves the Monitor into its own window.
6. **Validate** with steps 2–5 of that section: all three profiles, 64K and 128K, and 256K for Qwen4 (the 256K entry should be greyed out for the other two). The launcher should select the **RTX 3060 (12 GB)** preset by itself.
7. **Measure Qwen4** (below) and record the results in `benchmarks\RTX3060-RESULTS.md`. **Fallback:** if Qwen4 on Strata fails to load or is slow on the 3060, set `"engine": "llama"` in the RTX 3060 `qwen4` block of `systems.json`; that goes back to Unsloth `b12966` with the earlier settings, which are kept. Record which engine the 3060 ends up using.
8. **Commit and push** the 3060's results (the summary and engine logs, not models or engines) so the 4070 Ti SUPER side can set the 3060 defaults from them.

### Qwen4 on the RTX 3060

Measured and tuned on 2026-12-06 on the RTX 3060 (12 GB VRAM, 6-core Ryzen 5 3600, 32 GB DDR4):

- **Strata (default, `"engine": "strata"`)**: `int8` KV at every context size (`strataKv`), MTP drafter on (`strataMtp`, `--spec 3 --spec-min-p 0.5`), vision on (`strataVision`), and `"strataExtraArgs": ["--kv-grow", "--vram-reserve-mib", "256", "--no-coupled-draft"]`.
  - **Host RAM requirement (critical)**: Strata's RAM expert arena needs **16.25 GiB** of free host RAM at startup (aim for ≥18 GiB available in Task Manager). With 22.7–23.9 GiB free, Strata loads in ~27–28 s and decodes at **92–107 tok/s** with **1.0–1.65K tok/s** prompt reading. When only 11.1–13.6 GiB was free, Strata fell back to unbuffered SSD expert reads (`--mmap-experts`), dropping decode to **21–37 tok/s** and prompt reading to **525–613 tok/s**.
  - **Sweep results (RAM-arena mode)**:
    - **64K**: baseline `3,847` GPU slots (6.10 GiB) → **92.4** code / **93.7** prose / **1,488** read; tuned (`--kv-grow --vram-reserve-mib 256 --no-coupled-draft`) `4,315` slots (6.85 GiB, 92.7% hit rate) → **92.2** median (**97.1** peak) code / **99.3** prose / **1,488–1,500** read (11.7 GiB VRAM).
    - **128K**: baseline `3,270` slots (5.19 GiB) → **86.5** code / **93.5** prose; tuned `4,175–4,250` slots (6.63–6.74 GiB) → **90.9** code / **93.2** prose / **1,496** read. Real Pi session at 128K (medium thinking, 3 turns up to 11.6K prompt): **99.1 / 106.8 / 95.1 tok/s** decode, **1,017 / 1,486 / 1,649 tok/s** prompt read, 90.7–91.3% GPU cache hit rate.
    - **256K**: baseline `2,236` slots (3.55 GiB) → **83.5** code / **82.5** prose; tuned `4,120` slots (6.54 GiB) → **89.3** (peak **93.7**) code / **90.5** prose / **1,499** read (11.7 GiB VRAM).
    - **What hurt (left off)**: MTP off (`71.6 / 76.2 tok/s`), `--pool-workers 6/8/10` (`84.9 / 67.1 / 34.8 tok/s` — auto 5 workers is optimal), `--mtp-q4 proj`, `--expert-cache-per-layer`, `--ple-io mmap`, and `--kv k8v4` / `q4_0` (slower prefill).
- **`"llama"` fallback**: `UD-IQ4_XS`, f16 KV at 64K and 128K, `q8_0` at 256K (`kvType256k`; f16 on the 4070 Ti SUPER), `moeCacheMib` `auto`, `mtpDraft` 0, `mmproj-BF16.gguf`, `warmUpTokens` 256. Measured at 64K on 2026-12-04: `5,463 MiB` GPU MoE cache, **22.9 tok/s** decode, 11,827 MiB VRAM.

How the model uses memory on the `"llama"` fallback (Unsloth `b12966`), which decides what fits in 12 GB there. The KV and engram points also hold for Strata; the `--fit`, `--moe-cache-mib` and `-ot` points are llama.cpp-specific:

- Qwen4 35B-A3B is a mixture of experts with about 3B active parameters per token. `--fit on` keeps the attention, the shared weights and the KV cache on the GPU and leaves the routed experts in system RAM. `--moe-cache-mib auto` then turns the VRAM that is left into a cache of the most used experts. On the 4070 Ti SUPER that cache is 7,610 MiB at 64K (log line: `moe cache auto: all routed experts in host RAM, cache 7610 MiB (margin 1877 MiB)`), and decode runs at about 90 tok/s. On 12 GB expect a cache of roughly 3–4 GB and a lower speed; the size of that cache is the main number to record.
- Only 10 of the 40 layers keep a KV cache (the other 30 are Gated DeltaNet layers with a fixed-size state), so long context is cheap for this model: roughly 20 KB per token at f16. That is an estimate from the architecture, about **2.6 GB at 128K and 5.2 GB at 256K with f16 KV, half that with `q8_0`**. Every GB of KV comes out of the expert cache, so a longer context lowers decode speed rather than failing outright.
- The 11.5 GB engram (part 2) is never loaded into VRAM; the engine reads it from the SSD on demand. Don't add `-ot` overrides for it: any tensor override makes `--fit` abort.
- With 32 GB of RAM the routed experts (most of part 1's 20.5 GB) and the OS fit, but close other large programs while testing.

Checks through the launcher on Strata, RTX 3060 preset, Default thinking:

1. **Qwen4 / 64K**: note the load time (47 s on the 4070 Ti SUPER). Send a coding prompt of a few hundred tokens and a 1,000-token answer, and read decode tok/s from the Monitor (Last request); the 4070 Ti SUPER decoded at 174–188 tok/s through the launcher. The first request should already be at full speed (Strata needs no warm-up). Note peak VRAM, engine RAM, and the expert cache figures on the Monitor's engine card (Strata `/metrics`). Check `engine.log` in the run folder for errors. Send one image request.
2. **Qwen4 / 128K and 256K**: the same checks. On the 4070 Ti SUPER, MTP decode was 191 tok/s at 64K, 180 at 128K and 178 at 256K with an empty context. If either is much slower than 64K on the 3060, try `--kv-resident 16384` as above.
3. If Strata fails, or decodes slower than the `"llama"` fallback, set `"engine": "llama"` and run the checks below.

Checks on the `"llama"` fallback, RTX 3060 preset, Default thinking:

1. **Qwen4 / 64K**: after **Ready**, open **View logs** and find the `moe cache auto:` line in the engine log. Send a coding prompt of a few hundred tokens and a 1,000-token answer, and read decode tok/s from the Monitor (Last request). Note peak VRAM and engine RAM.
2. **Warm-up**: the first request after **Ready** should already run at full speed. If it is clearly slower than the second (it was about 35 tok/s rising to 90 on the 4070 Ti SUPER before the warm-up was added), raise `warmUpTokens` in the RTX 3060 block of `systems.json` to 512 and check again.
3. **Qwen4 / 128K**: the same checks. If the expert cache drops below about 2 GB or decode falls by more than a third against 64K, set `"kvType128k": "q8_0"` in the RTX 3060 `qwen4` block and retest. `q8_0` KV costs no accuracy: on the 4070 Ti SUPER it found all eight facts at ~120K and ~240K, the same as f16.
4. **MTP**: set `"mtpDraft": 1` and compare decode. On the 4070 Ti SUPER, MTP was slower once the MoE cache was on, but with a small cache on the 3060 it might win. Put it back to 0 if it doesn't.
5. **Qwen4 / 256K** (the 256K entry is enabled only for Qwen4): the same checks with the preset's `q8_0` KV. On the 4070 Ti SUPER the first request after the warm-up ran at about 41-45 tok/s and later ones at 57-63, with a 4 GB expert cache; expect much less on the 3060. A full 240K-token prompt takes about 7.5 minutes to read on the 4070 Ti SUPER.
6. **Projector on the CPU**: if VRAM is short, `"extraArgs": ["--no-mmproj-offload"]` frees about 0.9 GB for the expert cache; image requests get slower. Try it at 128K.
7. Optional, through the launcher: `benchmarks\qwen4-2026-12-04\test-launcher.ps1 -Only qwen4` runs the coding comparison used on the 4070 Ti SUPER, and `run_qwen4.py unsloth:iq4xs:moe:64` runs the engine sweep outside the launcher. `run_qwen4.py` finds the lab from its own folder; `test-launcher.ps1` starts `F:\InferenceLab\InferenceLab.exe`, so change that path (line 27) if the 3060's lab is elsewhere.

### Testing 128K to 512K context on the 3060 (manual)

The launcher offers 64K, 128K and, for Qwen4, 256K. This manual test is still the quickest way to compare KV types and 512K side by side. It runs the `"llama"` fallback (Unsloth `b12966`), not Strata. Close the launcher (or **Stop & unload**) first. This starts Qwen4 with the launcher's arguments on port 18090 for each case, sends three 1,024-token coding requests (the first one doubles as warm-up), and records decode speed, VRAM and the expert cache. Each case takes 2–4 minutes. A case that doesn't fit fails on its own line and the next one runs. (The block was syntax-checked but not run on the 4070 Ti SUPER; if a case fails, its `.log` says why.)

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

Judge each case by the second and third speeds (the first includes warm-up). Commit `benchmarks\qwen4-ctx-3060\` (the summary and the logs) and push it. With those numbers and the long-context result from the 4070 Ti SUPER (perfect recall at 240K with f16 and `q8_0`), set the 3060's KV types for the `"llama"` fallback: the **256K** option (Qwen4 only) and the **InferenceLab 256K** Pi provider were added on 2026-12-05, and the RTX 3060 preset starts with `q8_0` at 256K and f16 below. If 256K with `q8_0` leaves the expert cache under about 1 GB or decodes below about 15 tok/s, 256K isn't worth using on the 3060; if 128K is much slower than 64K, set `kvType128k` to `q8_0` too.

### Qwen4 results from the 4070 Ti SUPER (2026-12-05)

Finished; scripts, results and notes are in the folders below. They decide the Qwen4 defaults on both PCs. The first three were measured on Unsloth `b12966`, now the `"llama"` fallback.

- **Accuracy** (`benchmarks\qwen4-accuracy-2026-12-04\NOTES.md`): 60 LiveCodeBench problems, 22 embedded-C tasks compiled with `arm-none-eabi-gcc`, and 36 FreeCAD/KiCad tool-calling episodes against mock MCP servers. The launcher's settings (IQ4_XS, Default thinking, no cap, no `--reasoning-preserve`) scored best at 81.4%. Low, High and `UD-Q4_K_XL` were 3–4 points lower (not significant); a 24K thinking cap lost 6 points; Off scored 62% and solved only 37% of medium coding problems, though it matched Default on tool calling. **No change.**
- **Speed** (`benchmarks\qwen4-speed-2026-12-04\NOTES.md`): thread count and P-core pinning made no difference beyond run-to-run noise, and `--moe-cache-mib auto` beat fixed sizes (a fixed 9,216 MiB dropped to 56 tok/s). **No change.** Decode with an empty context: 85 tok/s at 64K, 81 at 128K and 59 at 256K with f16 KV; 73 at 256K and 37 at 512K with `q8_0`.
- **Long context** (`benchmarks\qwen4-longctx-2026-12-04\NOTES.md`): all eight facts found in every repeat at ~120K and ~240K tokens, with f16 and with `q8_0` KV, so `q8_0` costs no accuracy. With the context full, f16 decodes faster (52 against 38 tok/s at 240K), so f16 stays the choice on the 16 GB card; on the 3060, 256K probably needs `q8_0` to fit.
- **Engines** (`benchmarks\qwen4-engines-2026-12-05\NOTES.md`): Strata 0.2.26 (engine component 0.1.74) on our own `UD-IQ4_XS` with the MTP drafter decoded at 191 tok/s against 85 for Unsloth `b12966` at 64K (180 at 128K, 178 at 256K), read a 30K-token prompt at about 4,000 tok/s (about 6x faster), and needed no warm-up. Mainline llama.cpp `b13004` was slower than Unsloth. **Qwen4 moved to Strata.**
- **Pi** (`benchmarks\qwen4-pi-2026-12-05\NOTES.md`): through Pi, Strata passed 44 of 50 agentic tasks against 36 of 50 for Unsloth `b12966`, in 44% of the time. Through the launcher it loaded in 47 s at 64K, decoded at 174–188 tok/s and read an image correctly.

## RTX 3060 tuning priorities

- **Qwen4 35B-A3B**. Not yet run on the 3060; the full checklist and a 128K–512K context test are under [Qwen4 on the RTX 3060](#qwen4-on-the-rtx-3060). Start on Strata with the RTX 4070 Ti SUPER settings (`int8` KV, MTP, vision); its expert cache sizes itself from free VRAM. Check load time, decode speed and the engine card at 64K, 128K and 256K; if the long contexts are slow, try `"strataExtraArgs": ["--kv-resident", "16384"]`. If Strata fails or is slow, set `"engine": "llama"`: on Unsloth `b12966`, `--moe-cache-mib auto` picks the GPU expert cache from what the fit leaves and the engram stays on the SSD; check the log's MoE cache size and decode speed, then try `mtpDraft` 1 and, if VRAM is short, the projector on the CPU (`"extraArgs": ["--no-mmproj-offload"]`). `benchmarks\qwen4-2026-12-04\run_qwen4.py` runs the Unsloth sweep outside the launcher, and `test-launcher.ps1` beside it compares profiles through the launcher (`-Only qwen4` runs one; it was written for the 2026-12-04 profile set). `download.ps1` there has the pinned downloads (it also fetches the Q4_K_XL quant, which was slower and isn't needed).
- **Unsloth Q4**. Keep `q4_0` for both K and V and let `--fit on` place the tensors. To test DSpark on the 3060, run `python run_q4.py plain:64 dspark3:64` in `benchmarks\inkling-q4-speed-2026-12-01\` and set the RTX 3060 preset's `dsparkDraft` to 3 in `systems.json` if the geometric mean improves. On 12 GB more of the model runs on the CPU. If the driver starts paging or allocation fails, increase the fit margin above 768 MiB or lower the microbatch before changing quant or context. Confirm the requested 128K was actually allocated.
- **Gyro-S**. Keep `k8v4`, the 32K resident KV window, and DFlash2 for the first pass. Gyro-S needs about 27.6 GB for weights across RAM and VRAM, with the large n-gram table on disk. The source already used a mix of GPU, RAM, and file-backed experts. Check available host RAM, cache sizes, SSD reads, and draft acceptance. **Done on the 3060:** the fixed 15 workers from the i9 caused severe contention on the 6-core Ryzen (0.7–1.0 tok/s, 25 s warm-up, a watchdog stall). Automatic sizing (5 workers) gave 18.5–19.5 tok/s with a 1.8 s warm-up, so the RTX 3060 preset leaves `--pool-workers` out. If DFlash2 falls back or fails during warm-up, inspect its selected pack and the log before testing another setting. [Gyro memory and benchmark notes](https://github.com/Niko1221/Strata/blob/main/docs/GYRO.md)

Keep the same three profiles and both context choices in the GUI. If a combination fails on the target, capture its failure and test a reversible settings change. Record any unverified combination explicitly so it is clear what the user can expect.

## Performance reference

Source measurements below are on the 4070 Ti SUPER with 32 GB DDR5, using the earlier engines (Unsloth `b12675`, NInfer `2026-11-24.5`, Strata 0.1.67). Long-prompt throughput hasn't been re-measured on the new engines. The 64K and 128K values are decode tok/s for **prose / code**. The RTX 3060 columns were measured on 2026-11-25 and 2026-11-28 (Ryzen 5 3600, 32 GB DDR4-3200, PCIe 3.0), with the older engines and short prose/code prompts capped at 384 tokens. The last column is a 107–124K-token prompt at the 128K setting. Full detail is in `benchmarks\RTX3060-RESULTS.md`. Fresh long prompts can take much longer than decode rates suggest.

| Profile | 4070 Ti SUPER 64K | 4070 Ti SUPER 128K | RTX 3060 64K | RTX 3060 128K | RTX 3060 long prompt: prefill / decode |
|---|---:|---:|---:|---:|---:|
| Inkling Q3 + NInfer/DSpark (removed 2026-12-01) | 48.9 / 117.0 | 41.2 / 113.2 | 25.5 / 42.3 | 26.4 / 43.0 | 753 / 24.3 |
| Qwen4 35B-A3B IQ4_XS + Strata 0.2.26, int8 KV, MTP (official since 2026-12-05) | 190.9 decode with an empty context; ~30K-token prompt read at 4,071 tok/s; through the launcher 174–188 (`benchmarks\qwen4-engines-2026-12-05\NOTES.md`) | 179.8 (256K: 177.5) | 99.3 / 92.2 (tuned, 1,500 read) | 93.2 / 90.9 (Pi: 95–107; 256K: 90.5 / 89.3) | 1,649 / 95.1 (11.6K prompt in Pi) |
| Caveling Q4 + Unsloth CUDA (removed 2026-12-05) | 2026-12-01, DSpark 3, Pi medium: 84.6 tok/s on code; same per-token speed as Inkling Q4 but 60–63% less thinking, so answers finished 1.6–1.7× sooner (`benchmarks\caveling-2026-12-01\NOTES.md`) | not yet measured | not yet measured | not yet measured | not yet measured |
| Qwen4 35B-A3B IQ4_XS + Unsloth CUDA, MoE cache (the `"llama"` fallback since 2026-12-05) | 91.6 / 89.8 (2026-12-04, `b12966`, 800 tokens at temp 1; 39K-token prompt: 90.3 decode, 783 reading). Through the launcher with Pi medium: 87.8 on code (`benchmarks\qwen4-2026-12-04\NOTES.md`) | 84.3 / 86.6 | 22.9 (smoke, 5,463 MiB cache) | not yet measured | not yet measured |
| Inkling Q4 + Unsloth CUDA | 52.8 / 53.5 (2026-12-01, `b12827`, temp 1: plain 60.8 / 61.3, DSpark 3 50.6 / 92.6) | 45.8 / 45.2 (2026-12-01 DSpark 3: 49.2 / 91.0) | 22.2 / 22.3 | 20.2 / 20.0 | 117 / 15.0 |
| Qwen Gyro-S + Strata/DFlash2 | 69.8 / 78.0 | 60.2 / 76.1 | 18.5 / 19.5 | 17.1 / 19.5 | 858 / 10.6 |
| Bonsai 2.5 27B + PrismML/MTP (removed 2026-12-05) | Q2_0: not yet measured (short-prompt smoke 115–144) | Q2_0: not yet measured | PTQ1_0: 73.2 / 92.4 | PTQ1_0, `q4_0` KV: 73.4 / 94.0 | 394 / 50.9 |

On the 3060, peak VRAM stayed between 10.8 and 11.8 GB for every profile, and unloading returned it to the 0.5–0.65 GB idle level.

Q3's high source code speed was prompt-dependent, and the 128K code run hit its 512-token completion cap. Gyro-S is the least predictable estimate on the new machine because it depends on CPU and SSD work. Published RTX 3060 12 GB reference results put a different Inkling quant at 42.3 tok/s with NInfer and 24.0 tok/s with llama.cpp after 10K input. Strata reported 62.5 tok/s for Gyro-S in a different Ubuntu/MTP test. Those are reference points for a different workload and configuration. [NInfer measurements](https://github.com/iamwavecut/ninfer-all/blob/master/docs/inkling2.md) · [Strata measurements](https://github.com/Niko1221/Strata/blob/main/docs/GYRO.md)

Source evidence retained on the original PC for reference. The clean setup can proceed with the timings and profile settings above.

- `benchmarks\engine-update-2026-11-30\NOTES.md` covers the engine update, the NInfer pin bug, the GUI test matrix, the Bonsai smoke and image results, and the 2026-12-01 Max thinking test (`thinking-max.txt`), with the test scripts beside it.
- `benchmarks\qwen4-2026-12-04\` has the Qwen4 engine and flag sweep (Unsloth vs mainline llama.cpp, two quants, MoE cache, MTP, KV types, engram placement, vision projector), the downloader, and the launcher comparison with Caveling and Gyro-S.
- `benchmarks\qwen4-engines-2026-12-05\` compares Unsloth `b12966`, mainline llama.cpp `b13004` and Strata 0.2.26 for Qwen4, and holds `strata_prep.py`, which prepares the model for Strata. `benchmarks\qwen4-pi-2026-12-05\` has the 50-task Pi comparison of Strata and Unsloth.
- `benchmarks\caveling-2026-12-01\` compares Caveling Q4 with Inkling Q4 through the launcher and records why Caveling replaced Q3 (Caveling was removed on 2026-12-05).
- `benchmarks\inkling-q4-speed-2026-12-01\` compares plain decoding, the DSpark drafter, and the MoE expert cache for Q4 on the 4070 Ti SUPER, with the launcher check (`gui-dspark.txt`).
- `benchmarks\pi-integration-2026-11-30\` holds the Pi config, the test scripts that drive the launcher and Pi together, and their results (tool use, image input, and `reasoning_effort` handling per model).
- `benchmarks\decode-64k-128k-2026-11-25\results.jsonl` has per-request timings and draft counters. The selected rows are `ninfer-dspark`, `unsloth-plain`, and `strata-0.70-32`. Per-run directories contain engine logs with actual settings and memory.
- `benchmarks\32k-2026-11-25\results.jsonl` covers the earlier 32K engine sweep. `benchmarks\kv-cache-2026-11-25\results.jsonl` and companion logs cover cache experiments, including TurboQuant `turbo3` and KIVI-style packing work. The GUI uses the cache modes listed in the profile table.
- The active lab was renamed from `F:\Strata` to `F:\InferenceLab`. Some old scripts, installations, and the user's PATH still mention `F:\Strata`. The earlier Qwen3.6 experiments, discarded Inkling SQ-10, and slow Maya run are outside this clean setup. Official Basalt v0.5.7 failed the GPU check on the source's Ada GPU because it requires a Blackwell main card. That release also excludes the Ampere 3060 as the main GPU. [Basalt platform requirements](https://github.com/jesdga95/basalt/blob/main/docs/platforms.md)

The target setup is complete when the launcher controls behave as described, all three profiles serve completions at both context settings (Qwen4 also at 256K, and it answers an image request), and **Stop & unload** reliably releases the engine, port, and GPU memory. If a hardware or runtime blocker remains, report the affected profile and context as pending. Give the user the path to the working target launcher and the target benchmark results.
