param([string[]]$Contexts = @('65536','131072'))
$ErrorActionPreference = 'Stop'
$s = $PSScriptRoot; $lab = 'F:\InferenceLab'; $id = 'Ternary-Bonsai-2.5-27B-Q2_0-mtp'
$exe = "$lab\engines\prism-b12232-f702476\llama-server.exe"
$out = Join-Path $s 'runs'; $null = New-Item -ItemType Directory -Force $out

# Test image: a red circle with the number 42.
Add-Type -AssemblyName System.Drawing
$png = Join-Path $s 'test-image.png'
$bmp = New-Object System.Drawing.Bitmap 320, 240; $g = [System.Drawing.Graphics]::FromImage($bmp)
$g.Clear([System.Drawing.Color]::White); $g.FillEllipse([System.Drawing.Brushes]::Red, 60, 20, 200, 200)
$g.DrawString('42', (New-Object System.Drawing.Font 'Arial', 64, ([System.Drawing.FontStyle]::Bold)), [System.Drawing.Brushes]::White, 105, 75)
$g.Dispose(); $bmp.Save($png, [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
$b64 = [Convert]::ToBase64String([IO.File]::ReadAllBytes($png))

function Vram { [int]((nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits).Trim()) }
function Listening { [bool](Get-NetTCPConnection -LocalPort 8080 -State Listen -ErrorAction SilentlyContinue) }
function Chat($messages, $max) {
    $body = @{ model = $id; messages = $messages; max_tokens = $max; stream = $false } | ConvertTo-Json -Depth 10
    $t = [Diagnostics.Stopwatch]::StartNew()
    $r = Invoke-RestMethod 'http://127.0.0.1:8080/v1/chat/completions' -Method Post -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($body)) -TimeoutSec 600
    [pscustomobject]@{ s = [Math]::Round($t.Elapsed.TotalSeconds, 1); content = ("$($r.choices[0].message.content)" -replace '\s+', ' ').Trim()
        reasoning_chars = "$($r.choices[0].message.reasoning_content)".Length; finish = $r.choices[0].finish_reason
        prompt = $r.usage.prompt_tokens; completion = $r.usage.completion_tokens; timings = $r.timings }
}

$modes = @(@('off', @('--reasoning','off')), @('low', @('--reasoning-effort','medium','--reasoning-budget','1024')), @('default', @()))
foreach ($ctx in $Contexts) {
  foreach ($m in $modes) {
    $mode, $extra = $m
    $run = Join-Path $out ("{0:yyyyMMdd-HHmmss}-bonsai-{1}-{2}" -f (Get-Date), $ctx, $mode); $null = New-Item -ItemType Directory -Force $run
    $argv = @('--model',"$lab\models\bonsai\$id.gguf",'--mmproj',"$lab\models\bonsai\Ternary-Bonsai-2.5-27B-mmproj-BF16.gguf",'--alias',$id,
        '--ctx-size',$ctx,'--parallel','1','--fit','on','--fit-target','768','--flash-attn','on','--cache-type-k','q8_0','--cache-type-v','q8_0',
        '--cache-ram','0','--jinja') + $extra + @('--spec-type','draft-mtp','--spec-draft-n-min','0','--spec-draft-n-max','3','--spec-draft-p-min','0',
        '--temp','1.0','--top-p','0.95','--top-k','20','--min-p','0','--host','127.0.0.1','--port','8080')
    $quoted = $argv | ForEach-Object { if ($_ -match '\s') { '"' + $_ + '"' } else { $_ } }
    $base = Vram; $sw = [Diagnostics.Stopwatch]::StartNew()
    $p = Start-Process -FilePath $exe -ArgumentList $quoted -WorkingDirectory (Split-Path $exe) -WindowStyle Hidden -PassThru `
        -RedirectStandardOutput "$run\server.out.log" -RedirectStandardError "$run\server.err.log"
    try {
        while ($true) {
            if ($p.HasExited) { throw "exited during startup ($($p.ExitCode))" }
            if ($sw.Elapsed.TotalMinutes -gt 4) { throw 'not ready in 4 min' }
            try { if ((Invoke-RestMethod 'http://127.0.0.1:8080/v1/models' -TimeoutSec 3).data.id -contains $id) { break } } catch {}
            Start-Sleep -Milliseconds 800
        }
        $ready = [Math]::Round($sw.Elapsed.TotalSeconds, 1)
        $text = Chat @(@{ role = 'user'; content = 'What is 17 times 19? Give the number and one short sentence.' }) 8192
        $img = Chat @(@{ role = 'user'; content = @(@{ type = 'text'; text = 'What number is written in this image, and what colour is the circle? Answer in one sentence.' }, @{ type = 'image_url'; image_url = @{ url = "data:image/png;base64,$b64" } }) }) 8192
        $peak = Vram
        "{0} {1,-7} ready={2}s VRAM {3}->{4}" -f $ctx, $mode, $ready, $base, $peak
        "   text : {0}s finish={1} prompt={2} completion={3} thinking_chars={4} decode={5} tok/s draft={6}/{7} | {8}" -f $text.s, $text.finish, $text.prompt, $text.completion, $text.reasoning_chars, [Math]::Round($text.timings.predicted_per_second,1), $text.timings.draft_n_accepted, $text.timings.draft_n, ($text.content.Substring(0, [Math]::Min(100, $text.content.Length)))
        "   image: {0}s finish={1} prompt={2} completion={3} thinking_chars={4} | {5}" -f $img.s, $img.finish, $img.prompt, $img.completion, $img.reasoning_chars, ($img.content.Substring(0, [Math]::Min(140, $img.content.Length)))
    } catch { "{0} {1}: FAIL {2}" -f $ctx, $mode, $_ }
    finally {
        cmd /c "taskkill /PID $($p.Id) /T /F >nul 2>&1"; $w = [Diagnostics.Stopwatch]::StartNew(); while ((Listening) -and $w.Elapsed.TotalSeconds -lt 15) { Start-Sleep -Milliseconds 200 }; Start-Sleep 2
        "   stop : port_listening={0} vram_after={1}" -f (Listening), (Vram)
    }
  }
}
