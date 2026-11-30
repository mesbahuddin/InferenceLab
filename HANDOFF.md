# InferenceLab handoff for the RTX 3060 PC

Updated 2026-11-25. Use this guide to install and verify InferenceLab on the second PC.

## Requested end state

Set up the same **InferenceLab Windows launcher** on the target PC. It must list the same three model profiles, offer **64K and 128K** context and the **Thinking** selector, start one local engine at a time, and stop it and unload the model from the same window. Preserve the model variants and engines. Tune memory and worker settings only where the 12 GB card or the target CPU requires it, and record any changes and the measured results.

- **Source PC**: RTX 4070 Ti SUPER, 16 GB VRAM, Intel i9-14900KF, 32 GB DDR5-6600, Windows x64, NVIDIA driver 617.42. Active lab at `F:\InferenceLab`. This file lives at `F:\Local_AI_Workspace\HANDOFF.md`.
- **Target PC**: desktop RTX 3060 **12 GB**, Ampere `sm_86`, 32 GB DDR4. Confirm CPU, Windows version, RAM channels/speed, PCIe link, available RAM, driver, and NVMe space once there. The source PC’s CPU, RAM speed, drive letters, and Windows account name do not carry over. [RTX 3060 specifications](https://www.nvidia.com/en-us/geforce/graphics-cards/30-series/rtx-3060-3060ti/)
- Start with the handoff and launcher source only. All model weights, engine packages, and generated packs are acquired or built on the target PC.

## What the launcher does

Open `InferenceLab.exe` directly from the lab root. The launcher resolves the `models`, `engines`, `packs`, and `dflash2` directories beside the executable. Keep it at that root even if the target drive is different. Its API is `http://127.0.0.1:8080/v1`. **Open chat** opens the built-in web UI for Unsloth and Strata. NInfer is used through the OpenAI-compatible API. Each launch writes logs under `%LOCALAPPDATA%\InferenceLab\Runs\<timestamp>-<profile>`. Strata also writes that run's `strata.json` and `engine.log`.

Use **Stop & unload** to cancel a start or unload a running engine. Closing the launcher also stops its engine and child processes. The launcher checks port 8080 before starting and waits for the expected model ID on `/v1/models`. Keep all services bound to loopback. Check who owns a busy port before stopping any other process.

**Thinking** sets the launch default. The selector offers Default, Off, Low, Medium, and High. Off is available for Qwen only. For Inkling the launcher passes a 64-token budget for Default and Low, 512 for Medium, and 2,048 for High. NInfer/Unsloth also receive explicit effort for non-default selections. Strata receives `none`, `low`, `medium`, or `high`, with its own handling of the effort. Supported chat or API fields can override the launch default. Benchmark each comparison with the same thinking setting and note requests that hit the generation cap.

## Profiles and exact source settings

| Launcher row | Exact model and engine | Engine settings that matter for reproducing the profile |
|---|---|---|
| **Inkling 2 Mini · Q4** | `Inkling-2-Mini-UD-Q4_K_XL.gguf` with Unsloth llama.cpp **`b12675-mix-d14fe45`** Windows x64 CUDA 13 portable | `--fit on --fit-target 768 --flash-attn on --cache-type-k q4_0 --cache-type-v q4_0 --ubatch-size 128 --batch-size 512 --cache-ram 0 --jinja --spec-type none --no-reasoning-preserve`. Context via `--ctx-size`, one slot. |
| **Inkling 2 Mini · Q3** | `Inkling-2-Mini-UD-Q3_K_XL-ninfer-v3.ninfer` with NInfer Windows x64 CUDA 13.4. The source benchmark used **`2026-11-24.5+07bd967`**. Follow the clean-install section for the available build. | `--kv-dtype mxfp8 --expert-residency host --prefill-chunk 512 --host-cache-mib 512 --spec dspark`. Set `--max-context` and `--kv-capacity` to the same context. DSpark is in the pinned model artifact. |
| **Qwen 3.8 Flash-Next · Gyro-S** | `Qwen3.8-Flash-Next-Gyro-S-TQ1_0.gguf` with Strata CUDA engine and Python control **`0.1.67`** | `--pack` points to the prepared Gyro pack. `--native` and `--ple-gguf` point to the same GGUF. `--expert-cache auto --prefill auto --kv k8v4 --resident-experts --pool-workers 15 --prompt-cache-spread`, one slot. DFlash2 with `--spec 6 --draft-conf 0.70 --kv-resident 32768`. The source pool setting was for the i9. |

Exact construction, drive-independent paths, and the UI behavior live in `runscript\InferenceLab.Gui\Profile.cs`, `MainWindow.xaml`, `MainWindow.xaml.cs`, `EngineSession.cs`, and `EngineProcess.cs`. `runscript\Run-Inference.ps1` is the earlier broad test menu. It has different presets and expects a Strata CLI for some cases. The three-profile GUI is the deliverable.

## Clean install on the RTX 3060 PC

Start with the handoff and the seven WPF source/project files under `runscript\InferenceLab.Gui\`. `InferenceLab-Handoff.zip` contains both. Extract to an InferenceLab folder on a fast internal SSD, then use it as the lab root. The target downloads its own engines and weights, generates the Gyro runtime packs locally, and builds `InferenceLab.exe` from the supplied source. Allow about **130 GiB free** for the installation and temporary archives. Expect roughly **94 GB of downloads**. Drive letters and Windows usernames can differ.

### 1. Windows prerequisites

Use Windows 11 x64, a current NVIDIA driver that supports the CUDA 13.4 NInfer release, the x64 Microsoft Visual C++ 2015–2022 Redistributable, and the **.NET 8 x64 SDK** for building the WPF launcher. The framework-dependent launcher uses the **.NET 8 x64 Desktop Runtime**. Check `dotnet --list-sdks` and `dotnet --list-runtimes` for the SDK and `Microsoft.WindowsDesktop.App` 8.x. NInfer packages its own CUDA backend libraries. The source Unsloth/Strata environment had CUDA 13.2 runtime DLLs visible on PATH. If needed for those engines, install NVIDIA's CUDA 13 runtime/Toolkit and make `%CUDA_PATH%\bin\x64` and `%CUDA_PATH%\bin` visible to the launcher. Install 7-Zip to extract NInfer's release archive. [NVIDIA drivers](https://www.nvidia.com/en-us/drivers/) · [.NET 8 SDK and Desktop Runtime](https://dotnet.microsoft.com/en-us/download/dotnet/8.0) · [Visual C++ Redistributable](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist) · [7-Zip](https://www.7-zip.org/download.html)

### 2. Download the engines

Use a staging folder for the archives. Check their SHA-256 values before extracting them. The listed destinations are relative to the chosen lab root or the target user's `%LOCALAPPDATA%`.

| Public archive | SHA-256 | Extraction and expected executable |
|---|---|---|
| [Unsloth Windows x64 CUDA 13 portable](https://github.com/unslothai/llama.cpp/releases/download/b12675-mix-d14fe45/app-b12675-mix-d14fe45-windows-x64-cuda13-portable.zip) | `41f5ac63fcd2cb3bc16884e29ef197876a870fd03347a7d350fdb39513c2271b` | Extract to `engines\unsloth-b12675-mix-d14fe45\`, with `llama-server.exe` and its companion DLLs directly inside. |
| [NInfer 2026-11-25.2 Windows CUDA 13.4](https://github.com/iamwavecut/ninfer-all/releases/download/2026-11-25.2/ninfer-windows-x64-cuda13.4-sm75-80-86-89-120a-06a472370db1.7z.001) | `b6a7f1d9ef2b33a63e1786e9b77935ef12caba292523c239afa6249b066ebfe1` | Extract the `.7z.001` with 7-Zip. Keep the contents under `engines\ninfer-2026-11-25.2\ninfer-windows-x64-cuda13.4-sm75-80-86-89-120a-06a472370db1\`, with `ninfer-serve.exe` and its companion directories together. |
| [Strata 0.1.67 Windows control ZIP](https://github.com/Niko1221/Strata/releases/download/v0.2.21/strata-control-0.1.67-windows-x86_64.zip) | `f249e3ffba71bc79c6369d52ca6744995768b934d2d7ae6dd79fbef36962abe7` | Extract the public ZIP to both `%LOCALAPPDATA%\Programs\Strata\control\` and `%LOCALAPPDATA%\Strata\components\control\0.1.67\`. `python\python.exe`, `serve\server.py`, `data\expert-profile.bin`, and the bundled Python packages belong directly under those control roots. |
| [Strata 0.1.67 Windows CUDA 13 engine](https://github.com/Niko1221/Strata/releases/download/v0.2.21/strata-engine-0.1.67-windows-x86_64-cuda-cuda13.tar.gz) | `b0bdbed30de581f05e7ee0eeb16d7e35306740edfc16c8f8b2ea334541a19880` | Extract to `%LOCALAPPDATA%\Strata\components\engine\0.1.67-windows-x86_64-cuda-cuda13\`. Ensure `strata.exe`, the cuBLAS DLLs, and `engine-component.json` sit directly in that folder. Use the general `strata-engine` archive for Gyro-S. |

The downloaded Strata control ZIP was checked for the required layout. The launcher directly starts its bundled Python, control server, and versioned CUDA engine. The desktop application is unnecessary. The control and engine come from Strata release **v0.2.21**, component version **0.1.67**. The engine manifest lists `sm_86`. [Strata v0.2.21 release](https://github.com/Niko1221/Strata/releases/tag/v0.2.21)

**NInfer version difference.** The original `2026-11-24.5+07bd967` Windows download returned 404. The public `2026-11-25.2+06a472` release has an Ampere/CUDA 13.4 package, and its source lists the server flags used by our profile. Update the two NInfer directory names in the target copy of `Profile.cs` to the new path above, then validate the pinned Q3 artifact with DSpark. The original engine source remains available at commit `07bd967d6e1c5c35397ece25144bfb7b516996e2`. If the public replacement fails the compatibility tests, use the project's pinned Windows build instructions for `sm_86` and point the GUI to the resulting server. Record the build actually used. [Available NInfer release](https://github.com/iamwavecut/ninfer-all/releases/tag/2026-11-25.2) · [Exact source build instructions](https://github.com/iamwavecut/ninfer-all/blob/07bd967d6e1c5c35397ece25144bfb7b516996e2/docs/build-windows.md)

### 3. Download the three model files

Use the pinned URLs below. The Q3 main-branch file has since changed. Gyro-S v2 has the same filename and byte count as the v1 file used in our benchmarks, so verify its SHA-256. Use a resumable download and retain partial data across network interruptions. The artifact belongs at its final path only after its checksum matches.

| Download | Laboratory path | Bytes | SHA-256 |
|---|---|---:|---|
| [Inkling Q4 GGUF](https://huggingface.co/unsloth/Inkling-2-Mini-GGUF/resolve/8078d149286eec7193795413b9e0643da6d11fa1/Inkling-2-Mini-UD-Q4_K_XL.gguf) | `models\inkling-mainline\Inkling-2-Mini-UD-Q4_K_XL.gguf` | 17629760736 | `e64276656f072e9b2197a61723667cbdb71da66a716ffd966e572c21088f3cd3` |
| [Inkling Q3 NInfer artifact with DSpark](https://huggingface.co/WaveCut/Inkling-2-Mini-UD-Q3_K_XL-NInfer-v3/resolve/271a3abf900dfad3d238b54fb8b95d34b19e8917/Inkling-2-Mini-UD-Q3_K_XL-ninfer-v3.ninfer) | `models\ninfer\Inkling-2-Mini-UD-Q3_K_XL-ninfer-v3.ninfer` | 14493304576 | `8f2aa68fed5158d27f872a87e3bd7f33c6ee2dfa9343f7a3a07efffc3580cf49` |
| [Qwen Gyro-S v1 GGUF](https://huggingface.co/agentionai/Qwen3.8-Flash-Next-Gyro-GGUF/resolve/bdd066936a3a6d1b4fc9376bd526599043908a9a/Qwen3.8-Flash-Next-Gyro-S-TQ1_0.gguf) | `models\gyro-Gyro-S\Qwen3.8-Flash-Next-Gyro-S-TQ1_0.gguf` | 58487015808 | `c6ea1b08ca312f99095b27588ba35976b53f948268e7f91e7761926aa01d9c87` |

Example for the Q3 artifact. Use the other rows' paths, URLs, and hashes for their downloads. Re-run the example after an interruption to resume the `.part` file.

```powershell
$lab = 'F:\InferenceLab' # Replace with the target lab path if needed.
$path = Join-Path $lab 'models\ninfer\Inkling-2-Mini-UD-Q3_K_XL-ninfer-v3.ninfer'
$url = 'https://huggingface.co/WaveCut/Inkling-2-Mini-UD-Q3_K_XL-NInfer-v3/resolve/271a3abf900dfad3d238b54fb8b95d34b19e8917/Inkling-2-Mini-UD-Q3_K_XL-ninfer-v3.ninfer'
$sha256 = '8f2aa68fed5158d27f872a87e3bd7f33c6ee2dfa9343f7a3a07efffc3580cf49'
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

Use the installed Strata **0.1.67** tools. Gyro's `--experts-bin` allows the engine to use the SSD tier on a 32 GB machine. The pack tool also exports the tokenizer and chat template. Use a fresh output folder or verify a completed existing pack before repeating the conversion. The official DFlash2 fetch command downloads and verifies its stock weights and makes the engine packs. The converted `selq4` pack is the one our launcher expects. [Gyro pack layout](https://github.com/Niko1221/Strata/blob/main/docs/GYRO.md)

```powershell
$lab = 'F:\InferenceLab' # Use the target lab path.
$control = Join-Path $env:LOCALAPPDATA 'Strata\components\control\0.1.67'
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

1. Update the target copy of `Profile.cs` for the NInfer build installed above, then publish the launcher using the PowerShell block below. Put the new `InferenceLab.exe` at the lab root.
2. Confirm `nvidia-smi` reports the RTX 3060 with 12 GB and compute capability 8.6. Check the idle VRAM and system RAM. Close any locally running inference server that the user wants stopped. Port 8080 should have no listener at baseline.
3. Start the rebuilt GUI. Try **NInfer Q3 / 64K / Low** first. Wait for **Ready**, inspect `/v1/models`, and run a short completion. Verify the CUDA backend, effective context, and DSpark in the engine log.
4. Click **Stop & unload** and confirm the listening port clears, the engine process exits, and VRAM returns close to baseline. Repeat for **Unsloth Q4 / 64K / Low** and **Qwen Gyro-S / 64K / Off**. Check Unsloth's actual placement and KV type in its logs. Check Strata's generated config and `engine.log` for the selected local DFlash2 pack, `k8v4`, the resident KV window, and SSD expert reads. Test **Open chat** on Q4 and Gyro-S.
5. Repeat all three at **128K**, including a request that actually fills most of the window and leaves room for generated tokens. Verify that the effective window was preserved. Exercise Medium and High launch settings and confirm Off remains Qwen-only. Test closing the window with an engine running and stopping while another is starting. Leave the engines unloaded when finished.
6. Save local measurements and any tuning decisions to the target lab. Record model hash/version, exact launch settings, actual prompt and completion token counts, cached prefix tokens, prefill tok/s, time to first token, decode tok/s, peak VRAM and process RAM, and any significant SSD reads. Use the same code/prose workloads and thinking level for comparisons. Measure a fresh prompt separately from a cached follow-up. For a close comparison, ask for a beginner's guide to amateur astronomy as the prose prompt and a Python function that merges overlapping or touching intervals with assertions as the code prompt. Use about 57–59K prompt tokens at the 64K setting and 114–118K at the 128K setting, checking each tokenizer.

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

After unloading, `Get-NetTCPConnection -LocalPort 8080 -State Listen -ErrorAction SilentlyContinue` should return no listener. Compare `nvidia-smi` with the idle reading.

Publish the framework-dependent single-file GUI after adjusting the NInfer path. For later updates, retain the previous working executable before replacing it.

```powershell
$lab = 'F:\InferenceLab' # Use the actual target lab path.
$project = Join-Path $lab 'runscript\InferenceLab.Gui\InferenceLab.csproj'
$stage = Join-Path $lab 'runscript\InferenceLab.Gui\bin\target-publish'
dotnet publish $project -c Release -r win-x64 --self-contained false -p:PublishSingleFile=true -p:DebugType=None -o $stage
if ($LASTEXITCODE -ne 0) { throw 'Launcher build failed.' }
Copy-Item -LiteralPath (Join-Path $stage 'InferenceLab.exe') -Destination (Join-Path $lab 'InferenceLab.exe')
```

## RTX 3060 tuning priorities

- **NInfer Q3**. Keep host experts and MXFP8 KV. The source logs reported up to 1,754 MiB of KV at 64K and 3,066 MiB at 128K. NInfer lets the KV and expert cache share available VRAM. Check the smaller cache on the 3060, its hit rate, and whether expert sources spilled beyond pinned RAM. If decode is slow, compare DSpark on and off on the same prose and code prompts. The speedup varies with acceptance.
- **Unsloth Q4**. Keep `q4_0` for both K and V and let `--fit on` place the tensors. On 12 GB more of the model runs on the CPU. If the driver starts paging or allocation fails, increase the fit margin above 768 MiB or lower the microbatch before changing quant or context. Confirm the requested 128K was actually allocated.
- **Gyro-S**. Keep `k8v4`, the 32K resident KV window, and DFlash2 for the first pass. Gyro-S needs about 27.6 GB for weights across RAM and VRAM, with the large n-gram table on disk. The source already used a mix of GPU, RAM, and file-backed experts. Check available host RAM, cache sizes, SSD reads, and draft acceptance. The fixed 15 workers came from the source i9. If the target has fewer physical cores, compare automatic pool sizing or a sensible worker count for that CPU and record the change. If DFlash2 falls back or fails during warm-up, inspect its selected pack and the log before testing another setting. [Gyro memory and benchmark notes](https://github.com/Niko1221/Strata/blob/main/docs/GYRO.md)

Keep the same three profiles and both context choices in the GUI. If a combination fails on the target, capture its failure and test a reversible settings change. Record any unverified combination explicitly so it is clear what the user can expect.

## Performance reference

Source measurements below are on the 4070 Ti SUPER with 32 GB DDR5. The 64K and 128K values are decode tok/s for **prose / code**. The RTX 3060 columns are rough planning estimates for a mostly filled context and one request, assuming dual-channel DDR4 and NVMe. The 3060 PC has yet to be tested. Fresh long prompts can take much longer than decode rates suggest.

| Profile | 4070 Ti SUPER 64K measured | 4070 Ti SUPER 128K measured | RTX 3060 64K estimate | RTX 3060 128K estimate |
|---|---:|---:|---:|---:|
| Inkling Q3 + NInfer/DSpark | 48.9 / 117.0 | 41.2 / 113.2 | 25–50 | 20–40 |
| Inkling Q4 + Unsloth CUDA | 52.8 / 53.5 | 45.8 / 45.2 | 12–25 | 8–20 |
| Qwen Gyro-S + Strata/DFlash2 | 69.8 / 78.0 | 60.2 / 76.1 | 25–50 | 20–45 |

Q3's high source code speed was prompt-dependent, and the 128K code run hit its 512-token completion cap. Gyro-S is the least predictable estimate on the new machine because it depends on CPU and SSD work. Published RTX 3060 12 GB reference results put a different Inkling quant at 42.3 tok/s with NInfer and 24.0 tok/s with llama.cpp after 10K input. Strata reported 62.5 tok/s for Gyro-S in a different Ubuntu/MTP test. Those are reference points for a different workload and configuration. [NInfer measurements](https://github.com/iamwavecut/ninfer-all/blob/master/docs/inkling2.md) · [Strata measurements](https://github.com/Niko1221/Strata/blob/main/docs/GYRO.md)

Source evidence retained on the original PC for reference. The clean setup can proceed with the timings and profile settings above.

- `benchmarks\decode-64k-128k-2026-11-25\results.jsonl` has per-request timings and draft counters. The selected rows are `ninfer-dspark`, `unsloth-plain`, and `strata-0.70-32`. Per-run directories contain engine logs with actual settings and memory.
- `benchmarks\32k-2026-11-25\results.jsonl` covers the earlier 32K engine sweep. `benchmarks\kv-cache-2026-11-25\results.jsonl` and companion logs cover cache experiments, including TurboQuant `turbo3` and KIVI-style packing work. The GUI uses the cache modes listed in the profile table.
- The active lab was renamed from `F:\Strata` to `F:\InferenceLab`. Some old scripts, installations, and the user's PATH still mention `F:\Strata`. The earlier Qwen3.6 experiments, discarded Inkling SQ-10, and slow Maya run are outside this clean setup. Official Basalt v0.5.7 failed the GPU check on the source's Ada GPU because it requires a Blackwell main card. That release also excludes the Ampere 3060 as the main GPU. [Basalt platform requirements](https://github.com/jesdga95/basalt/blob/main/docs/platforms.md)

The target setup is complete when the launcher controls behave as described, all three profiles serve completions at both context settings, and **Stop & unload** reliably releases the engine, port, and GPU memory. If a hardware or runtime blocker remains, report the affected profile and context as pending. Give the user the path to the working target launcher and the target benchmark results.
