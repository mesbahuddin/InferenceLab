$ErrorActionPreference = 'Stop'
$lab = 'F:\InferenceLab'
$files = @(
 @('https://github.com/PrismML-Eng/llama.cpp/releases/download/prism-b12232-f702476/llama-prism-b12232-f702476-bin-win-cuda-13.3-x64.zip', "$lab\staging\engines-2026-11-30\llama-prism-b12232-f702476-bin-win-cuda-13.3-x64.zip", '20601cbf586ca4383b6c0cd9fc8020d24a45b5240da37b445bd01cf4676c5a6c'),
 @('https://github.com/PrismML-Eng/llama.cpp/releases/download/prism-b12232-f702476/cudart-llama-bin-win-cuda-13.3-x64.zip', "$lab\staging\engines-2026-11-30\cudart-llama-bin-win-cuda-13.3-x64.zip", '1462a050eb4c684921ba51dcc4cc488a036674c3e73e9945ee705b854808d03e'),
 @('https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF/resolve/28a7093cc25bc151cc2b284c5570f12ce343fdcf/Ternary-Bonsai-2.5-27B-Q2_0-mtp.gguf', "$lab\models\bonsai\Ternary-Bonsai-2.5-27B-Q2_0-mtp.gguf", 'b0f83de8481c3200c529aef5fb495dbfedf2a4a3f017f7a3ea0a69c67be1d306'),
 @('https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF/resolve/28a7093cc25bc151cc2b284c5570f12ce343fdcf/Ternary-Bonsai-2.5-27B-mmproj-BF16.gguf', "$lab\models\bonsai\Ternary-Bonsai-2.5-27B-mmproj-BF16.gguf", 'e287342d92332fa3577ed1d42e921dac9370c08da58ba9337fa450f6cc76cfd7')
)
foreach ($f in $files) {
    $url, $path, $sha = $f
    $null = New-Item -ItemType Directory -Force (Split-Path -Parent $path)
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
