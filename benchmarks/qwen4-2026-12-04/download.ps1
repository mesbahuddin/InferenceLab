# Qwen4-35B-A3B phase 1 downloads (2026-12-04): two llama.cpp engines, two Unsloth quants, the shared engram and the vision projector.
# Resumable: re-run after an interruption. Each file is moved into place only after its SHA-256 matches.
$ErrorActionPreference = 'Stop'
$lab = 'F:\InferenceLab'
$stage = Join-Path $lab 'downloads'
$hf = 'https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/85a51187d937d87d799be9a10fa30732ee31432c'
$q = Join-Path $lab 'models\qwen4'

function Get-Verified($url, $path, $sha) {
    # Hugging Face throttles one connection to ~1.3 MB/s, so fetch.py downloads 64 MiB ranges over 8 connections.
    for ($i = 0; $i -lt 5; $i++) {
        python "$PSScriptRoot\fetch.py" $url $path $sha 8
        if ($LASTEXITCODE -eq 0) { return }
        "retry $i (fetch exit $LASTEXITCODE)"; Start-Sleep 10
    }
    throw "Download failed: $path"
}

function Expand-Engine($zip, $dir) {
    if (Test-Path -LiteralPath $dir) { "have $dir"; return }
    Expand-Archive -LiteralPath $zip -DestinationPath $dir
    "extracted $dir"
}

# Engines
$u = Join-Path $stage 'app-b12966-mix-e49c75f-windows-x64-cuda13-portable.zip'
Get-Verified 'https://github.com/unslothai/llama.cpp/releases/download/b12966-mix-e49c75f/app-b12966-mix-e49c75f-windows-x64-cuda13-portable.zip' $u '190c1b2ea6bcfa0014ff6943db25870db0002caf8f988d07bb8446b71024894c'
Expand-Engine $u (Join-Path $lab 'engines\unsloth-b12966-mix-e49c75f')
$m = Join-Path $stage 'llama-b12977-bin-win-cuda-13.5-x64.zip'
$mr = Join-Path $stage 'cudart-llama-bin-win-cuda-13.5-x64.zip'
Get-Verified 'https://github.com/ggml-org/llama.cpp/releases/download/b12977/llama-b12977-bin-win-cuda-13.5-x64.zip' $m '9498ee96fc0f1864422d0d9cc82edb0d5e604e3dc1b4dc80560d356a5d623a6e'
Get-Verified 'https://github.com/ggml-org/llama.cpp/releases/download/b12977/cudart-llama-bin-win-cuda-13.5-x64.zip' $mr 'c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba'
$md = Join-Path $lab 'engines\llama-b12977-cuda13.5'
if (-not (Test-Path $md)) { Expand-Archive -LiteralPath $m -DestinationPath $md; Expand-Archive -LiteralPath $mr -DestinationPath $md -Force; "extracted $md" }

# Models: the engram (part 2) is the same file for both quants, so it is downloaded once and hard-linked.
$engram = '419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4'
Get-Verified "$hf/UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00002-of-00002.gguf" "$q\UD-IQ4_XS\Qwen4-35B-A3B-UD-IQ4_XS-00002-of-00002.gguf" $engram
Get-Verified "$hf/UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf" "$q\UD-IQ4_XS\Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf" '513d029c8c267ee07c9d6742dd9958629bb73d4046604524ce3a6734b813120c'
Get-Verified "$hf/mmproj-BF16.gguf" "$q\mmproj-BF16.gguf" 'db3ccef727493272bd338ca87a3e186caaf5fe442118de1c561f7e07ac15a70e'
$link = "$q\UD-Q4_K_XL\Qwen4-35B-A3B-UD-Q4_K_XL-00002-of-00002.gguf"
if (-not (Test-Path $link)) { New-Item -ItemType Directory -Force (Split-Path $link) | Out-Null; New-Item -ItemType HardLink -Path $link -Target "$q\UD-IQ4_XS\Qwen4-35B-A3B-UD-IQ4_XS-00002-of-00002.gguf" | Out-Null; "linked $link" }
Get-Verified "$hf/UD-Q4_K_XL/Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf" "$q\UD-Q4_K_XL\Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf" 'c70ce391c1a6bb464837e52c5c5648292cb48b7ab38fb01b2238ed0676b97cb8'
'ALL DONE'
