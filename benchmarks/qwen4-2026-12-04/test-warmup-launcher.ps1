# Cold start of Qwen4 through the launcher with its warm-up: empty the file cache, start the profile (64K, Default),
# record the status shown while warming and the time to Ready, then send one real request through 8080.
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$A = [System.Windows.Automation.AutomationElement]; $TS = [System.Windows.Automation.TreeScope]
function ById($root, $id) { $root.FindFirst($TS::Descendants, (New-Object System.Windows.Automation.PropertyCondition($A::AutomationIdProperty, $id))) }
function ByName($root, $name) { $root.FindFirst($TS::Descendants, (New-Object System.Windows.Automation.PropertyCondition($A::NameProperty, $name))) }
function Invoke($el) { $el.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke() }
function SelectItem($el) { $el.GetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern).Select() }
function PickCombo($win, $comboId, $text) {
    $c = ById $win $comboId; $c.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern).Expand(); Start-Sleep -Milliseconds 300
    SelectItem (ByName $c $text); $c.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern).Collapse(); Start-Sleep -Milliseconds 200
}
function Status($win) { "{0} | {1}" -f (ById $win 'StatusTitle').Current.Name, (ById $win 'StatusDetails').Current.Name }

$evict = 'F:\InferenceLab\models\gyro-Gyro-S\Qwen3.8-Flash-Next-Gyro-S-TQ1_0.gguf'
$sw = [Diagnostics.Stopwatch]::StartNew(); $buf = New-Object byte[] (64MB); $f = [IO.File]::OpenRead($evict)
while ($f.Read($buf, 0, $buf.Length) -gt 0) { }; $f.Close(); "file cache emptied in $([math]::Round($sw.Elapsed.TotalSeconds)) s"

$p = Start-Process 'F:\InferenceLab\InferenceLab.exe' -PassThru; Start-Sleep 6; $p.Refresh()
$win = $A::RootElement.FindFirst($TS::Children, (New-Object System.Windows.Automation.AndCondition(
    (New-Object System.Windows.Automation.PropertyCondition($A::ProcessIdProperty, $p.Id)), (New-Object System.Windows.Automation.PropertyCondition($A::NameProperty, 'InferenceLab')))))
$row = (ById $win 'ModelPicker').FindAll($TS::Children, [System.Windows.Automation.Condition]::TrueCondition) | ? { $_.Current.Name -like 'Qwen4*' } | Select-Object -First 1
SelectItem $row; Start-Sleep -Milliseconds 300
PickCombo $win 'ContextPicker' '64K'; PickCombo $win 'ThinkingPicker' 'Default'
Invoke (ById $win 'StartButton'); $sw.Restart(); $seen = @{}
while ($sw.Elapsed.TotalSeconds -lt 300) {
    $s = Status $win
    if (-not $seen.ContainsKey($s)) { $seen[$s] = 1; "{0,5:0.0} s  {1}" -f $sw.Elapsed.TotalSeconds, $s }
    if ($s -match '^(Running|Engine error|Failed)') { break }
    Start-Sleep -Milliseconds 250
}
python "$PSScriptRoot\first_request.py"
$run = Get-ChildItem "$env:LOCALAPPDATA\InferenceLab\Runs" -Directory | Sort-Object Name | Select-Object -Last 1
"requests.jsonl ($($run.Name)): $(Get-Content (Join-Path $run.FullName 'requests.jsonl') -Raw -ErrorAction SilentlyContinue)"
Invoke (ById $win 'StopButton'); Start-Sleep 8; "$(Status $win)"
$win.GetCurrentPattern([System.Windows.Automation.WindowPattern]::Pattern).Close()
