# Starts Inkling Q4 through the launcher on each system preset and checks the DSpark setting reaches llama-server.
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$A = [System.Windows.Automation.AutomationElement]; $TS = [System.Windows.Automation.TreeScope]
function ById($root, $id) { $root.FindFirst($TS::Descendants, (New-Object System.Windows.Automation.PropertyCondition($A::AutomationIdProperty, $id))) }
function ByName($root, $name) { $root.FindFirst($TS::Descendants, (New-Object System.Windows.Automation.PropertyCondition($A::NameProperty, $name))) }
function Row($win, $like) { (ById $win 'ModelPicker').FindAll($TS::Children, [System.Windows.Automation.Condition]::TrueCondition) | Where-Object { $_.Current.Name -like $like } | Select-Object -First 1 }
function Invoke($el) { $el.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke() }
function SelectItem($el) { $el.GetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern).Select() }
function PickCombo($win, $comboId, $like) {
    $c = ById $win $comboId; $c.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern).Expand(); Start-Sleep -Milliseconds 300
    $item = $c.FindAll($TS::Descendants, (New-Object System.Windows.Automation.PropertyCondition($A::ControlTypeProperty, [System.Windows.Automation.ControlType]::ListItem))) | Where-Object { $_.Current.Name -like $like } | Select-Object -First 1
    if (-not $item) { $item = ByName $c $like }
    SelectItem $item; $c.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern).Collapse(); Start-Sleep -Milliseconds 300
}
function Status($win) { "{0} | {1}" -f (ById $win 'StatusTitle').Current.Name, (ById $win 'StatusDetails').Current.Name }
function WaitStatus($win, $pattern, $sec) { $sw = [Diagnostics.Stopwatch]::StartNew(); while ($sw.Elapsed.TotalSeconds -lt $sec) { $s = Status $win; if ($s -match $pattern) { return $s }; Start-Sleep -Milliseconds 500 }; throw "timeout waiting for '$pattern'; last: $(Status $win)" }

$p = Start-Process 'F:\InferenceLab\InferenceLab.exe' -PassThru; Start-Sleep 6; $p.Refresh(); $win = $A::FromHandle($p.MainWindowHandle)
foreach ($c in @(@('*4070*', 'draft-dspark'), @('*3060*', 'spec-type none'))) {
    $sys, $expect = $c
    PickCombo $win 'SystemPicker' $sys
    SelectItem (Row $win 'Inkling*Q4'); Start-Sleep -Milliseconds 300
    PickCombo $win 'ContextPicker' '64K'; PickCombo $win 'ThinkingPicker' 'Default'
    Invoke (ById $win 'StartButton')
    try {
        "=== $sys : $(WaitStatus $win '^Running' 240)"
        $cmd = (Get-CimInstance Win32_Process -Filter "Name='llama-server.exe'").CommandLine
        "has '$expect': $($cmd -match [regex]::Escape($expect)) | n-max 3: $($cmd -match 'spec-draft-n-max 3')"
        $body = @{ model = 'Inkling-2-Mini-UD-Q4_K_XL'; messages = @(@{ role = 'user'; content = 'Write a Python function that merges overlapping intervals, with a docstring and three asserts. Code only.' }); max_tokens = 600; stream = $false } | ConvertTo-Json -Depth 5
        $r = Invoke-RestMethod 'http://127.0.0.1:8080/v1/chat/completions' -Method Post -ContentType application/json -Body $body -TimeoutSec 300
        "code request: $($r.timings.predicted_n) tokens at $([Math]::Round($r.timings.predicted_per_second, 1)) tok/s | draft $($r.timings.draft_n_accepted)/$($r.timings.draft_n)"
    } catch { "=== $sys FAIL $_" }
    Invoke (ById $win 'StopButton'); $null = WaitStatus $win '^(Idle|Engine error)' 30; Start-Sleep 2
    "port free: $(-not (Get-NetTCPConnection -LocalPort 8080 -State Listen -EA SilentlyContinue)) | llama-server gone: $(-not (Get-Process llama-server -EA SilentlyContinue))"
}
$win.GetCurrentPattern([System.Windows.Automation.WindowPattern]::Pattern).Close()
