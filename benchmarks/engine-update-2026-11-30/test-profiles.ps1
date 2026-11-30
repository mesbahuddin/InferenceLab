param([switch]$New, [string[]]$Extra = @(), [string]$NinferExe = '', [string[]]$Cases = @('inkling-q3:65536','inkling-q4:65536','qwen-gyro:65536','inkling-q3:131072','inkling-q4:131072','qwen-gyro:131072'))
# Mirrors runscript\InferenceLab.Gui\Profile.cs Prepare() exactly, then smoke-tests each engine.
$ErrorActionPreference = 'Stop'
$lab = 'F:\InferenceLab'; $models = "$lab\models"; $engines = "$lab\engines"; $local = $env:LOCALAPPDATA
$out = Join-Path $PSScriptRoot 'runs'; $null = New-Item -ItemType Directory -Force $out
$results = Join-Path $PSScriptRoot 'results.jsonl'
$addr = @('--host','127.0.0.1','--port','8080')
if ($New) {
    $unslothDir = 'unsloth-b12827-mix-034de92'
    $NinferExe = "$engines\ninfer-2026-11-30.1\ninfer-windows-x64-cuda13.4-sm75-80-86-89-120a-ea419b06f8ac\ninfer-serve.exe"
    $strataVer = '0.1.70'; $strataControl = "$local\Strata\components\control\0.1.70"
    $results = Join-Path $PSScriptRoot 'results-new.jsonl'
} else { $unslothDir = 'unsloth-b12675-mix-d14fe45'; $strataVer = '0.1.67'; $strataControl = "$local\Programs\Strata\control" }

function VramMiB { [int]((nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits).Trim()) }
function Listening { [bool](Get-NetTCPConnection -LocalPort 8080 -State Listen -ErrorAction SilentlyContinue) }
function Kill-Tree($procId) { cmd /c "taskkill /PID $procId /T /F >nul 2>&1"; Get-Process llama-server,ninfer-serve,strata -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue }
function FreeRamMiB { [int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1024) }

foreach ($case in $Cases) {
    $id, $ctx = $case.Split(':'); $size = $ctx
    $run = Join-Path $out ("{0:yyyyMMdd-HHmmss}-{1}-{2}" -f (Get-Date), $id, $ctx); $null = New-Item -ItemType Directory -Force $run
    $r = [ordered]@{ profile = $id; context = [int]$ctx; ok = $false }
    if (Listening) { $r.error = 'port 8080 busy before start'; ($r | ConvertTo-Json -Compress) | Add-Content $results; continue }
    $w = [Diagnostics.Stopwatch]::StartNew(); while ((FreeRamMiB) -lt 16000 -and $w.Elapsed.TotalSeconds -lt 60) { Start-Sleep 2 }
    $r.free_ram_start = FreeRamMiB; $r.vram_base = VramMiB

    switch ($id) {
        'inkling-q4' {
            $exe = "$engines\$unslothDir\llama-server.exe"; $cwd = Split-Path $exe; $modelId = 'Inkling-2-Mini-UD-Q4_K_XL'
            $argv = @('--model',"$models\inkling-mainline\Inkling-2-Mini-UD-Q4_K_XL.gguf",'--ctx-size',$size,'--parallel','1','--fit','on','--fit-target','768',
                '--flash-attn','on','--cache-type-k','q4_0','--cache-type-v','q4_0','--ubatch-size','128','--batch-size','512','--cache-ram','0','--jinja',
                '--reasoning-budget','64','--reasoning','on','--reasoning-effort','low','--spec-type','none','--no-reasoning-preserve') + $addr
        }
        'inkling-q3' {
            $exe = "$engines\ninfer-2026-11-24.5\ninfer-windows-x64-cuda13.4-sm75-80-86-89-120a-07bd967d6e1c\ninfer-serve.exe"; $cwd = Split-Path $exe; $modelId = 'Inkling-2-Mini-UD-Q3_K_XL'
            $argv = @("$models\ninfer\Inkling-2-Mini-UD-Q3_K_XL-ninfer-v3.ninfer",'--max-context',$size,'--kv-capacity',$size,'--kv-dtype','mxfp8',
                '--default-thinking-budget','64','--default-reasoning-effort','low','--expert-residency','host',
                '--prefill-chunk','512','--host-cache-mib','512','--spec','dspark') + $Extra + $addr
            if ($NinferExe) { $exe = $NinferExe; $cwd = Split-Path $exe }
        }
        'bonsai-27b' {
            $exe = "$engines\prism-b12232-f702476\llama-server.exe"; $cwd = Split-Path $exe; $modelId = 'Ternary-Bonsai-2.5-27B-Q2_0-mtp'
            $argv = @('--model',"$models\bonsai\Ternary-Bonsai-2.5-27B-Q2_0-mtp.gguf",'--mmproj',"$models\bonsai\Ternary-Bonsai-2.5-27B-mmproj-BF16.gguf",'--alias',$modelId,
                '--ctx-size',$size,'--parallel','1','--fit','on','--fit-target','768','--flash-attn','on','--cache-type-k','q8_0','--cache-type-v','q8_0',
                '--cache-ram','0','--jinja') + $Extra + @('--spec-type','draft-mtp','--spec-draft-n-min','0','--spec-draft-n-max','3','--spec-draft-p-min','0',
                '--temp','1.0','--top-p','0.95','--top-k','20','--min-p','0') + $addr
        }
        'qwen-gyro' {
            $installed = $strataControl; $components = "$local\Strata\components"; $modelId = 'qwen3.8-flash-next-gyro-gyro-s'
            $exe = "$installed\python\python.exe"; $cwd = $installed
            $gyro = "$models\gyro-Gyro-S\Qwen3.8-Flash-Next-Gyro-S-TQ1_0.gguf"; $pack = "$lab\packs\gyro-gyro-s"
            $baseline = @('--pack',$pack,'--native',$gyro,'--ple-gguf',$gyro,'--expert-profile',"$installed\data\expert-profile.bin",
                '--expert-cache','auto','--prefill','auto','--max-context',$size,'--kv','k8v4','--resident-experts','--pool-workers','15','--prompt-cache-spread')
            $config = Join-Path $run 'strata.json'
            [ordered]@{ exe = "$components\engine\$strataVer-windows-x86_64-cuda-cuda13\strata.exe"; args = $baseline; args_written = $baseline; args_derived = $baseline; cwd = $installed
                tokenizer = "$pack\tokenizer"; model_name = $modelId; lib_dirs = @(); gpu = 0; gpus_asked = $true; parallel = 1; port = 8080; host = '127.0.0.1'
                drafting = 'dflash2'; open_browser = $false; reasoning_effort = 'none'; log = (Join-Path $run 'engine.log')
                user_args = @('--spec','6','--draft-conf','0.70','--kv-resident','32768') } | ConvertTo-Json -Depth 5 | Set-Content -Encoding utf8 $config
            $argv = @('-u',"$components\control\$strataVer\serve\server.py",'--engine','strata','--config',$config,'--parallel','1','--shutdown-timeout','3') + $addr
        }
    }

    $quoted = $argv | ForEach-Object { if ($_ -match '[\s"]') { '"' + ($_ -replace '"','\"') + '"' } else { $_ } }
    $sw = [Diagnostics.Stopwatch]::StartNew()
    $p = Start-Process -FilePath $exe -ArgumentList $quoted -WorkingDirectory $cwd -WindowStyle Hidden -PassThru `
        -RedirectStandardOutput (Join-Path $run 'server.out.log') -RedirectStandardError (Join-Path $run 'server.err.log')
    $peak = 0
    try {
        $ready = $false
        while ($sw.Elapsed.TotalMinutes -lt 6) {
            if ($p.HasExited) { throw "engine exited during startup (code $($p.ExitCode))" }
            try { $m = Invoke-RestMethod 'http://127.0.0.1:8080/v1/models' -TimeoutSec 3; if ($m.data | Where-Object { $_.id -like "*$modelId*" }) { $ready = $true; break } } catch {}
            $peak = [Math]::Max($peak, (VramMiB)); Start-Sleep -Milliseconds 850
        }
        if (-not $ready) { throw 'not ready within 6 minutes' }
        $r.ready_s = [Math]::Round($sw.Elapsed.TotalSeconds, 1); $r.within_launcher_3min = $r.ready_s -lt 180
        $r.model_id = ($m.data | Select-Object -First 1).id
        $body = @{ model = $r.model_id; messages = @(@{ role = 'user'; content = 'What is 17 times 19? Give the number and one short sentence.' }); temperature = 0; max_tokens = 512; stream = $false } | ConvertTo-Json -Depth 6
        $t = [Diagnostics.Stopwatch]::StartNew()
        $res = Invoke-RestMethod 'http://127.0.0.1:8080/v1/chat/completions' -Method Post -ContentType application/json -Body $body -TimeoutSec 300
        $r.request_s = [Math]::Round($t.Elapsed.TotalSeconds, 2)
        $r.answer = $res.choices[0].message.content; $r.finish = $res.choices[0].finish_reason
        $r.usage = $res.usage; $r.correct = [bool]($r.answer -match '323')
        $r.completion_tps = if ($res.usage.completion_tokens) { [Math]::Round($res.usage.completion_tokens / $t.Elapsed.TotalSeconds, 1) } else { $null }
        $peak = [Math]::Max($peak, (VramMiB)); $r.vram_peak = $peak
        $r.ok = $true
    } catch { $r.error = "$_" }
    finally {
        $st = [Diagnostics.Stopwatch]::StartNew(); Kill-Tree $p.Id
        while ((Listening) -and $st.Elapsed.TotalSeconds -lt 15) { Start-Sleep -Milliseconds 200 }
        Start-Sleep 3
        $r.port_freed = -not (Listening); $r.vram_after = VramMiB
        $r.leftover = @(Get-Process llama-server,ninfer-serve,strata -ErrorAction SilentlyContinue | ForEach-Object Name)
        $r.run_dir = $run
    }
    ($r | ConvertTo-Json -Compress -Depth 5) | Add-Content $results
    "{0} {1}: ok={2} ready={3}s answer={4} err={5}" -f $id, $ctx, $r.ok, $r.ready_s, ("$($r.answer)" -replace '\s+',' ').Substring(0, [Math]::Min(80, "$($r.answer)".Length)), $r.error
}
