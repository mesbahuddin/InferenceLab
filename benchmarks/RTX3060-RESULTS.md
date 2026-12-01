# InferenceLab RTX 3060 Target Setup & Benchmark Report

Date: 2026-11-25  
Lab root: `c:\InferenceLab-Handoff`  
Launcher: `c:\InferenceLab-Handoff\InferenceLab.exe` (previous build retained at `InferenceLab.exe.bak`)

## Target Hardware & Software

- **GPU**: NVIDIA GeForce RTX 3060 12 GB (`sm_86`, 12,288 MiB VRAM, driver `621.24`, PCIe Gen 3 x16, ~527–646 MiB idle VRAM)
- **CPU**: AMD Ryzen 5 3600 (6 physical cores / 12 logical processors, 3.6 GHz base)
- **RAM**: 32 GB (2 × 16 GB) Dual-Channel DDR4-3200
- **OS**: Windows 11 Pro x64 (`10.0.26300`)
- **Storage**: Lexar SSD NM620 1 TB internal NVMe (`C:` drive, 202 GB free before install)
- **Runtime prerequisites**:
  - Visual C++ Redistributable x64 (`v14.52.37029.00`) and 7-Zip already present.
  - Installed **.NET 8.0.428 x64 SDK** + **Microsoft.WindowsDesktop.App 8.0.34** user-scoped to `%LOCALAPPDATA%\Microsoft\dotnet` and set user environment variable `DOTNET_ROOT`.
  - Copied `cublas64_13.dll` and `cublasLt64_13.dll` from Strata's CUDA 13 engine into `engines\unsloth-b12675-mix-d14fe45\` so Unsloth's `ggml-cuda.dll` detects `CUDA0: NVIDIA GeForce RTX 3060` without requiring a full system CUDA Toolkit install.

## Installed Engines, Models & Packs (All SHA-256 Verified)

| Component | Version / Artifact | Verification |
|---|---|---|
| Unsloth llama.cpp | `b12675-mix-d14fe45` Windows x64 CUDA 13 portable | Archive SHA-256 `41f5ac63...` (exact match) |
| NInfer | `2026-11-25.3+5fe3107` Windows x64 CUDA 13.4 (`sm75-80-86-89-120a`) | Archive SHA-256 `ddd112d3...` (matched official `SHA256SUMS`; `2026-11-25.2` returned 404) |
| Strata Control & Engine | `v0.2.21` / component `0.1.67` CUDA 13 | Control ZIP `f249e3ff...`, Engine `b0bdbed3...` (exact match) |
| Inkling Q4 GGUF | `models\inkling-mainline\Inkling-2-Mini-UD-Q4_K_XL.gguf` | 17,629,760,736 B, SHA-256 `e6427665...` (exact match) |
| Inkling Q3 NInfer | `models\ninfer\Inkling-2-Mini-UD-Q3_K_XL-ninfer-v3.ninfer` | 14,493,304,576 B, SHA-256 `8f2aa68f...` (exact match) |
| Qwen Gyro-S v1 GGUF | `models\gyro-Gyro-S\Qwen3.8-Flash-Next-Gyro-S-TQ1_0.gguf` | 58,487,015,808 B, SHA-256 `c6ea1b08...` (exact match) |
| Gyro-S Runtime Pack | `packs\gyro-gyro-s\` (`experts.bin`, `dense.bin`, `tokenizer\`) | `experts.bin` 25,794,969,600 B (`4e92b2d6...`), `dense.bin` 1,538,035,200 B (`23f06527...`) — bit-for-bit match |
| DFlash2 Selector Pack | `dflash2\qwen3.8-flash-next-dflash2.q4_0-selq4.pack` | SHA-256 `4a42b982...` (exact match) |

## Target Changes & Tuning Decisions (`Profile.cs`)

1. **NInfer engine path updated** to `engines\ninfer-2026-11-25.3\ninfer-windows-x64-cuda13.4-sm75-80-86-89-120a-5fe3107796c0\ninfer-serve.exe` (since `2026-11-25.2` returned 404).
2. **Removed hardcoded `--pool-workers 15` from Qwen Gyro-S** so Strata auto-sizes the CPU expert pool (`5` workers on the 6-core / 12-thread Ryzen 5 3600, one per physical core + host on core 0):
   - With `--pool-workers 15`, 15 spin-waiting threads on 12 logical cores caused severe contention: `0.7–1.0 tok/s`, 25.1 s warm-up, 4,188 µs/expert, and a 60 s stall watchdog reset (HTTP 503) on the third request.
   - With automatic sizing (`5` workers), warm-up dropped to `1.8 s`, CPU expert latency dropped to `263 µs/expert` (16× faster), and decode jumped to **18.5 / 19.5 tok/s** (prose / code) — a **~26× speedup** with zero stalls.
3. **All other profile settings preserved** (NInfer MXFP8 KV + host experts + DSpark; Unsloth `--fit on --fit-target 768 --cache-type-k q4_0 --cache-type-v q4_0`; Strata `k8v4` + `--kv-resident 32768` + DFlash2 `--spec 6 --draft-conf 0.70`).

## Measured Performance (RTX 3060 12 GB + Ryzen 5 3600 + 32 GB DDR4-3200)

Workloads: `smoke` (17×19, max 256), `prose` (amateur astronomy guide, max 384), `code` (`merge_intervals` + asserts, max 384 — note code runs hit the 384-token cap), and `long` (107K–124K prompt tokens at 128K context, max 192).

### 64K Context

| Profile | Thinking | Load (s) | Smoke (tok/s) | Prose (tok/s) | Code* (tok/s) | Peak VRAM (MiB) | Unload VRAM (MiB) |
|---|---|---:|---:|---:|---:|---:|---:|
| Inkling Q3 (NInfer + DSpark) | Low | 15.9 | 52.2 | 25.5 | 42.3 | 11,659 | 617 |
| Inkling Q4 (Unsloth CUDA) | Low | 20.7 | 19.6 | 22.2 | 22.3 | 11,104 | 616 |
| Qwen Gyro-S (Strata + DFlash2, 5 workers) | Off | 39.5 | 12.5 | 18.5 | 19.5 | 10,756 | 527 |

### 128K Context (Including Full-Window Long-Context Test)

| Profile | Thinking | Load (s) | Prose / Code* (tok/s) | Long Prompt (tok) | Long Prefill (tok/s) | Long Decode (tok/s) | Peak VRAM (MiB) | Unload VRAM (MiB) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Inkling Q3 (NInfer + DSpark) | Low | 15.8 | 26.4 / 43.0 | 124,247 | 753.4 | 24.3 | 11,776 | 527 |
| Inkling Q4 (Unsloth CUDA) | Low | 21.0 | 20.2 / 20.0 | 124,247 | 116.9 | 15.0 | 11,192 | 646 |
| Qwen Gyro-S (Strata + DFlash2, auto 5 workers) | Off | 39.4 | 17.1 / 19.5 | 107,457 | 858.3 | 10.6 | 10,881 | 635 |

### Additional Checks Verified

- **Thinking levels**: Verified `Medium` (512 budget) on NInfer Q3 / 64K (50.9 tok/s, 153 output tokens) and `High` (2,048 budget) on Unsloth Q4 / 64K (20.8 tok/s, 125 output tokens); `Off` remains restricted to Qwen Gyro-S in `Profile.cs`.
- **Launcher binary**: `InferenceLab.exe` starts and exits cleanly using `DOTNET_ROOT=%LOCALAPPDATA%\Microsoft\dotnet`.
- **Unload cleanup**: Every run released port `8080` and returned VRAM to baseline (~527–646 MiB). The raw per-run logs and `results.json` files were in `benchmarks\rtx3060-runs\` until the 2026-12-01 repo cleanup; they remain in git history.

## Added Profile (2026-11-28): Ternary Bonsai 2.5 · 27B (`PTQ1_0 + MTP`)

- **Model**: `models\bonsai-2.5\Ternary-Bonsai-2.5-27B-PTQ1_0-mtp.gguf` (6,232,818,944 B, SHA-256 `e0fc5f3d47b9c926d52677d303b19df356a2376614b3e1cb9973865fc04ca431`, exact match)
- **Engine**: PrismML `llama.cpp` fork `prism-b12232-f702476` Windows x64 CUDA 13.3 (`engines\prism-b12232-f702476\llama-server.exe` + `cublas64_13.dll` / `cublasLt64_13.dll`)
- **Profile tuning**:
  - Consumer NVIDIA MTP preset: `--spec-type draft-mtp --spec-draft-n-min 0 --spec-draft-n-max 3 --spec-draft-p-min 0`, `--min-p 0`, `--parallel 1`, `--fit on --fit-target 768`.
  - KV cache: `q8_0` at 64K and `q4_0` at 128K (with `q8_0` at 128K, ~1.8 GB desktop VRAM caused `--fit` to spill layers to CPU and drop decode to 9.4–12.0 tok/s; switching 128K to `q4_0` keeps 100% of layers in VRAM and restores 73–94 tok/s decode and 50.9 tok/s at 107K context).
  - Thinking modes: `Default` (template `xhigh`), `Off` (`--reasoning off`), `Low` (`medium` + `--reasoning-budget 256`), `Medium` (`medium`), `High` (`xhigh`). Built-in web UI enabled (**Open chat** supported).

| Context | KV Cache | Thinking | Load (s) | Smoke (tok/s) | Prose (tok/s) | Code* (tok/s) | Long Prompt (tok) | Long Prefill / Decode (tok/s) | Peak VRAM (MiB) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 64K | `q8_0` | Off | 5.3 | 68.6 | 73.2 | 92.4 | — | — | 11,015 |
| 64K | `q8_0` | Low | 5.3 | 90.1 | — | — | — | — | 10,998 |
| 128K | `q4_0` | Off | 5.3 | 71.1 | 73.4 | 94.0 | 107,457 | 394.2 / 50.9 | 11,065 |

