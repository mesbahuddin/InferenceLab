# Qwen4 35B-A3B vs Caveling 2 Mini Q4 vs Gyro-S, each started from the launcher (RTX 4070 Ti SUPER preset, 64K, Default thinking).
# For each model: start it, check the engine card, run run_compare.py through the 8080 pass-through, then unload.
param([int]$Repeats = 1, [string[]]$Only)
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

$models = @(
    [pscustomobject]@{ Row = 'Qwen4*'; Id = 'qwen4-35b-a3b'; Label = 'qwen4' },
    [pscustomobject]@{ Row = 'Caveling*'; Id = 'Caveling-2-Mini-Q4_K_M'; Label = 'caveling' },
    [pscustomobject]@{ Row = 'Qwen 3.8*'; Id = 'qwen3.8-flash-next-gyro-gyro-s'; Label = 'gyro' }) | ? { -not $Only -or $_.Label -in $Only }

$p = Start-Process 'F:\InferenceLab\InferenceLab.exe' -PassThru; Start-Sleep 6; $p.Refresh(); $win = Win $p.Id 'InferenceLab'
"models in picker: $(((ById $win 'ModelPicker').FindAll($TS::Children, [System.Windows.Automation.Condition]::TrueCondition) | % { $_.Current.Name }) -join ' / ')"
Invoke (ById $win 'MonitorButton'); Start-Sleep 1
foreach ($m in $models) {
    SelectItem (Row $win $m.Row); Start-Sleep -Milliseconds 300
    PickCombo $win 'ContextPicker' '64K'; PickCombo $win 'ThinkingPicker' 'Default'
    Invoke (ById $win 'StartButton')
    try {
        $sw = [Diagnostics.Stopwatch]::StartNew()
        "=== $($m.Id): $(WaitStatus $win '^Running' 600) (load $([math]::Round($sw.Elapsed.TotalSeconds)) s)"
        "    /v1/models: $((curl.exe -s http://127.0.0.1:8080/v1/models | ConvertFrom-Json).data.id -join ', ')"
        & python "$PSScriptRoot\run_compare.py" $m.Label $m.Id $Repeats
        $t = Texts $(if ($d = ById $win 'MonitorView') { $d } else { Win $p.Id 'InferenceLab Monitor' }); if ($t -match '(Engine · .*?)\| Current request') { "    engine card: $($Matches[1])" }
    } catch { "=== $($m.Id) FAIL $_" }
    Invoke (ById $win 'StopButton'); "    $(WaitStatus $win '^(Idle|Engine error)' 60)"
    Start-Sleep 3
}
Win $p.Id 'InferenceLab' | % { $_.GetCurrentPattern([System.Windows.Automation.WindowPattern]::Pattern).Close() }
