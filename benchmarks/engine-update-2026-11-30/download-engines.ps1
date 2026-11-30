$ErrorActionPreference = 'Stop'
$stage = 'F:\InferenceLab\staging\engines-2026-11-30'
$null = New-Item -ItemType Directory -Force $stage
$files = @(
 @('https://github.com/unslothai/llama.cpp/releases/download/b12827-mix-034de92/app-b12827-mix-034de92-windows-x64-cuda13-portable.zip','be3a71f42c59b6f658bef1affb921d10d28be599e8befef3d2ae786d1532b4c6'),
 @('https://github.com/iamwavecut/ninfer-all/releases/download/2026-11-30.1/ninfer-windows-x64-cuda13.4-sm75-80-86-89-120a-ea419b06f8ac.7z.001','fa5c17fc0df6b7e6ac91015c129242b82becc64a51c4e0192d58c0362469ee70'),
 @('https://github.com/iamwavecut/ninfer-all/releases/download/2026-11-30.1/SHA256SUMS-ninfer-windows-x64-cuda13.4-sm75-80-86-89-120a-ea419b06f8ac.txt','34240111857302a0ce5c21608aa4bb2d9b64ad8404296b52438f13eff6d0b692'),
 @('https://github.com/Niko1221/Strata/releases/download/v0.2.23/strata-control-0.1.70-windows-x86_64.zip','e820f85237464d8dcfbec3d65d39765a5b378a5f7de9067774c4d22781f6ed5a'),
 @('https://github.com/Niko1221/Strata/releases/download/v0.2.23/strata-engine-0.1.70-windows-x86_64-cuda-cuda13.tar.gz','b8a45d1c495af4ff37fe7a1db530646214ffee80a99145aefd856f2d9cfd6757')
)
foreach ($f in $files) {
    $url, $sha = $f; $path = Join-Path $stage (Split-Path $url -Leaf)
    if (-not (Test-Path -LiteralPath $path)) {
        $part = "$path.part"
        curl.exe --fail --location --continue-at - --retry 5 --silent --show-error --output $part $url
        if ($LASTEXITCODE -ne 0) { throw "Download interrupted: $part" }
        if ((Get-FileHash -LiteralPath $part).Hash -ne $sha) { throw "SHA-256 mismatch: $part" }
        Move-Item -LiteralPath $part -Destination $path
    }
    if ((Get-FileHash -LiteralPath $path).Hash -ne $sha) { throw "SHA-256 mismatch: $path" }
    "OK $(Split-Path $path -Leaf)"
}
Get-Content (Join-Path $stage 'SHA256SUMS-ninfer-windows-x64-cuda13.4-sm75-80-86-89-120a-ea419b06f8ac.txt')
