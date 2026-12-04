# End-to-end check of the Monitor (2026-12-01): each engine runs behind the launcher's pass-through on 8080
# (engine on 18181). Sends a plain request, a streamed request and a Pi tool-calling task through 8080, then
# reads the Monitor window and requests.jsonl, and confirms both ports are free after unloading.
param([string[]]$Only)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$A = [System.Windows.Automation.AutomationElement]; $TS = [System.Windows.Automation.TreeScope]
function ById($root, $id) { $root.FindFirst($TS::Descendants, (New-Object System.Windows.Automation.PropertyCondition($A::AutomationIdProperty, $id))) }
function ByName($root, $name) { $root.FindFirst($TS::Descendants, (New-Object System.Windows.Automation.PropertyCondition($A::NameProperty, $name))) }
function Row($win, $like) { (ById $win 'ModelPicker').FindAll($TS::Children, [System.Windows.Automation.Condition]::TrueCondition) | Where-Object { $_.Current.Name -like $like } | Select-Object -First 1 }
function Invoke($el) { $el.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke() }
function SelectItem($el) { $el.GetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern).Select() }
function PickCombo($win, $comboId, $text) {
    $c = ById $win $comboId; $c.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern).Expand(); Start-Sleep -Milliseconds 300
    SelectItem (ByName $c $text); $c.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern).Collapse(); Start-Sleep -Milliseconds 200
}
function Status($win) { "{0} | {1}" -f (ById $win 'StatusTitle').Current.Name, (ById $win 'StatusDetails').Current.Name }
function WaitStatus($win, $pattern, $sec) { $sw = [Diagnostics.Stopwatch]::StartNew(); while ($sw.Elapsed.TotalSeconds -lt $sec) { $s = Status $win; if ($s -match $pattern) { return $s }; Start-Sleep -Milliseconds 500 }; throw "timeout waiting for '$pattern'; last: $(Status $win)" }
function Listening($port) { [bool](Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue) }
function MonitorText($proc) {
    $mon = $A::RootElement.FindFirst($TS::Children, (New-Object System.Windows.Automation.AndCondition(
        (New-Object System.Windows.Automation.PropertyCondition($A::ProcessIdProperty, $proc.Id)),
        (New-Object System.Windows.Automation.PropertyCondition($A::NameProperty, 'InferenceLab Monitor')))))
    if (-not $mon) { return '(monitor window not found)' }
    $texts = $mon.FindAll($TS::Descendants, (New-Object System.Windows.Automation.PropertyCondition($A::ControlTypeProperty, [System.Windows.Automation.ControlType]::Text)))
    ($texts | % { $_.Current.Name } | ? { $_ }) -join ' | '
}

$pi = Join-Path $env:USERPROFILE '.pi\agent\bin\pi.cmd'
$work = Join-Path $PSScriptRoot 'work'
$engines = @(
    [pscustomobject]@{ Row = 'Inkling*Q4'; Id = 'Inkling-2-Mini-UD-Q4_K_XL' },
    [pscustomobject]@{ Row = 'Caveling*'; Id = 'Caveling-2-Mini-Q4_K_M' },
    [pscustomobject]@{ Row = 'Qwen*'; Id = 'qwen3.8-flash-next-gyro-gyro-s' },
    [pscustomobject]@{ Row = '*Bonsai*'; Id = 'bonsai-2.5-27b' }) | ? { -not $Only -or $_.Id -in $Only }

# Since 2026-12-04 the Monitor docks beside the launcher by default; this test drives its own window, so it sets
# window mode for the run and puts the saved preference back at the end.
$settingsFile = Join-Path $env:LOCALAPPDATA 'InferenceLab\settings.json'
$savedSettings = if (Test-Path $settingsFile) { Get-Content $settingsFile -Raw } else { $null }
New-Item -ItemType Directory -Force (Split-Path $settingsFile) | Out-Null
Set-Content $settingsFile '{ "MonitorMode": "window" }' -Encoding utf8
$p = Start-Process 'F:\InferenceLab\InferenceLab.exe' -PassThru; Start-Sleep 6; $p.Refresh(); $win = $A::FromHandle($p.MainWindowHandle)
# The launcher starts with the Monitor docked: the first click closes the panel, the second opens the window.
Invoke (ById $win 'MonitorButton'); Start-Sleep 1
Invoke (ById $win 'MonitorButton'); Start-Sleep 1
"monitor before start: $(MonitorText $p)"
foreach ($e in $engines) {
    $row = $e.Row; $id = $e.Id
    SelectItem (Row $win $row); Start-Sleep -Milliseconds 300
    PickCombo $win 'ContextPicker' '64K'; PickCombo $win 'ThinkingPicker' 'Default'
    Invoke (ById $win 'StartButton'); Start-Sleep 1
    try {
        # While loading, 8080 answers 503 instead of refusing the connection.
        $early = & curl.exe -s -o NUL -w '%{http_code}' http://127.0.0.1:8080/v1/models
        "=== $id | while loading 8080 says HTTP $early | engine port 18181 listening: $(Listening 18181)"
        "    $(WaitStatus $win '^Running' 300)"

        $body = @{ model = $id; max_tokens = 400; stream = $false; messages = @(@{ role = 'user'; content = 'In two sentences: why is the sky blue?' }) } | ConvertTo-Json -Depth 5
        $r = Invoke-RestMethod 'http://127.0.0.1:8080/v1/chat/completions' -Method Post -ContentType application/json -Body $body -TimeoutSec 600
        "    plain: finish=$($r.choices[0].finish_reason) usage=$($r.usage.prompt_tokens)/$($r.usage.completion_tokens)"

        $sbody = @{ model = $id; max_tokens = 800; stream = $true; stream_options = @{ include_usage = $true }
            messages = @(@{ role = 'user'; content = 'Write a Python function that checks whether a string is a palindrome, ignoring case and punctuation.' }) } | ConvertTo-Json -Depth 5 -Compress
        $tmp = Join-Path $env:TEMP 'monitor-stream.json'; [IO.File]::WriteAllText($tmp, $sbody)
        $sse = & curl.exe -s -N http://127.0.0.1:8080/v1/chat/completions -H 'Content-Type: application/json' --data-binary "@$tmp"
        "    streamed: $(@($sse | ? { $_ -like 'data:*' }).Count) events, ends with [DONE]: $([bool]($sse | ? { $_ -eq 'data: [DONE]' }))"
        "    live during stream would show in the window; now: $(MonitorText $p)"

        Remove-Item $work -Recurse -Force -EA SilentlyContinue; New-Item -ItemType Directory $work | Out-Null
        Push-Location $work
        try { $out = & cmd /c "`"$pi`" --print --no-session --model inferencelab-64k/$id --thinking low `"Create a file named hello.txt containing exactly the word hi. Then reply with: done`" 2>&1" } finally { Pop-Location }
        $hello = Join-Path $work 'hello.txt'
        "    pi tool task: hello.txt=$(if (Test-Path $hello) { (Get-Content $hello -Raw).Trim() } else { 'missing' }) | reply: $((($out | Out-String).Trim() -split "`n")[-1])"

        $run = Get-ChildItem "$env:LOCALAPPDATA\InferenceLab\Runs" -Directory | Sort-Object Name | Select-Object -Last 1
        $log = Join-Path $run.FullName 'requests.jsonl'
        "    requests.jsonl ($run):"
        if (Test-Path $log) { Get-Content $log | % { $j = $_ | ConvertFrom-Json; "      #$($j.id) $($j.path) stream=$($j.stream) status=$($j.status) prompt=$($j.promptTokens) cached=$($j.cachedTokens) ttft=$($j.ttft) prefill=$($j.prefillTps) think=$($j.thinkingTokens) answer=$($j.answerTokens) decode=$($j.decodeTps) draft=$($j.draftAcceptance) finish=$($j.finish) $($j.seconds)s" } } else { '      (missing)' }
        "    monitor: $(MonitorText $p)"
    } catch { "=== $id FAIL $_" }
    Invoke (ById $win 'StopButton'); $null = WaitStatus $win '^(Idle|Engine error)' 40
    "    after unload: $(Status $win) | 8080 listening: $(Listening 8080) | 18181 listening: $(Listening 18181)"
    Start-Sleep 2
}
# Close the launcher by its title: with the Monitor open, the process's "main window" may be the Monitor.
$main = $A::RootElement.FindFirst($TS::Children, (New-Object System.Windows.Automation.AndCondition(
    (New-Object System.Windows.Automation.PropertyCondition($A::ProcessIdProperty, $p.Id)),
    (New-Object System.Windows.Automation.PropertyCondition($A::NameProperty, 'InferenceLab')))))
$main.GetCurrentPattern([System.Windows.Automation.WindowPattern]::Pattern).Close()
Start-Sleep 2
if ($savedSettings) { Set-Content $settingsFile $savedSettings -Encoding utf8 -NoNewline } else { Remove-Item $settingsFile -ErrorAction SilentlyContinue }
