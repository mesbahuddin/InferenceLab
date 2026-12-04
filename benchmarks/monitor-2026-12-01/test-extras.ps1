# Check of the Monitor extras (2026-12-01): the engine details card and the always-on-top overlay, on all four engines.
# For each engine: start at 64K, open the overlay, read both during a streamed coding request and after it, then unload.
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
function Win($procId, $name) { $A::RootElement.FindFirst($TS::Children, (New-Object System.Windows.Automation.AndCondition(
    (New-Object System.Windows.Automation.PropertyCondition($A::ProcessIdProperty, $procId)), (New-Object System.Windows.Automation.PropertyCondition($A::NameProperty, $name))))) }
function Texts($el) { if (-not $el) { return '(window not found)' }; ($el.FindAll($TS::Descendants, (New-Object System.Windows.Automation.PropertyCondition($A::ControlTypeProperty, [System.Windows.Automation.ControlType]::Text))) | % { $_.Current.Name } | ? { $_ }) -join ' | ' }
function EngineCard($proc) { $t = Texts (Win $proc.Id 'InferenceLab Monitor'); if ($t -match '(Engine · .*?)\| Current request') { $Matches[1] } else { $t } }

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
$p = Start-Process 'F:\InferenceLab\InferenceLab.exe' -PassThru; Start-Sleep 6; $p.Refresh(); $win = Win $p.Id 'InferenceLab'
# The launcher starts with the Monitor docked: the first click closes the panel, the second opens the window.
Invoke (ById $win 'MonitorButton'); Start-Sleep 1
Invoke (ById $win 'MonitorButton'); Start-Sleep 1
Invoke (ById (Win $p.Id 'InferenceLab Monitor') 'OverlayButton'); Start-Sleep 1
"overlay with no model: $(Texts (Win $p.Id 'InferenceLab Overlay'))"
foreach ($e in $engines) {
    SelectItem (Row $win $e.Row); Start-Sleep -Milliseconds 300
    PickCombo $win 'ContextPicker' '64K'; PickCombo $win 'ThinkingPicker' 'Default'
    Invoke (ById $win 'StartButton'); Start-Sleep 2
    try {
        "=== $($e.Id)"
        "    overlay while loading: $(Texts (Win $p.Id 'InferenceLab Overlay'))"
        $null = WaitStatus $win '^Running' 300
        $body = @{ model = $e.Id; max_tokens = 1500; stream = $true
            messages = @(@{ role = 'user'; content = 'Write a Python class for an LRU cache with get, put and a docstring for each method.' }) } | ConvertTo-Json -Depth 5 -Compress
        $tmp = Join-Path $env:TEMP 'extras-stream.json'; [IO.File]::WriteAllText($tmp, $body)
        $job = Start-Job { param($f) & curl.exe -s -N http://127.0.0.1:8080/v1/chat/completions -H 'Content-Type: application/json' --data-binary "@$f" | Out-Null } -ArgumentList $tmp
        Start-Sleep 4
        "    overlay during request: $(Texts (Win $p.Id 'InferenceLab Overlay'))"
        "    engine card during request: $(EngineCard $p)"
        $null = Wait-Job $job -Timeout 300; Remove-Job $job -Force; Start-Sleep 3
        "    overlay after request: $(Texts (Win $p.Id 'InferenceLab Overlay'))"
        "    engine card after request: $(EngineCard $p)"
    } catch { "=== $($e.Id) FAIL $_" }
    Invoke (ById $win 'StopButton'); $null = WaitStatus $win '^(Idle|Engine error)' 60
    "    overlay after unload: $(Texts (Win $p.Id 'InferenceLab Overlay'))"
    Start-Sleep 2
}
Win $p.Id 'InferenceLab' | % { $_.GetCurrentPattern([System.Windows.Automation.WindowPattern]::Pattern).Close() }
Start-Sleep 2; "launcher still running after close: $(-not $p.HasExited)"
Start-Sleep 2
if ($savedSettings) { Set-Content $settingsFile $savedSettings -Encoding utf8 -NoNewline } else { Remove-Item $settingsFile -ErrorAction SilentlyContinue }
