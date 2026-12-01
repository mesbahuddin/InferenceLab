# Checks the Max thinking level: enabled only for Inkling, passes the 24K budget to both Inkling engines,
# and lets a hard prompt think past the old 2048-token High cap.
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$A = [System.Windows.Automation.AutomationElement]; $TS = [System.Windows.Automation.TreeScope]
function ById($root, $id) { $root.FindFirst($TS::Descendants, (New-Object System.Windows.Automation.PropertyCondition($A::AutomationIdProperty, $id))) }
function ByName($root, $name) { $root.FindFirst($TS::Descendants, (New-Object System.Windows.Automation.PropertyCondition($A::NameProperty, $name))) }
function Row($win, $like) { (ById $win 'ModelPicker').FindAll($TS::Children, [System.Windows.Automation.Condition]::TrueCondition) | Where-Object { $_.Current.Name -like $like } | Select-Object -First 1 }
function Invoke($el) { $el.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke() }
function SelectItem($el) { $el.GetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern).Select() }
function Combo($win, $id) { ById $win $id }
function PickCombo($win, $comboId, $text) {
    $c = Combo $win $comboId; $c.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern).Expand(); Start-Sleep -Milliseconds 300
    SelectItem (ByName $c $text); $c.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern).Collapse(); Start-Sleep -Milliseconds 200
}
function MaxEnabled($win) { $c = Combo $win 'ThinkingPicker'; $c.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern).Expand(); Start-Sleep -Milliseconds 300
    $e = (ByName $c 'Max').Current.IsEnabled; $c.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern).Collapse(); Start-Sleep -Milliseconds 200; $e }
function Status($win) { "{0} | {1}" -f (ById $win 'StatusTitle').Current.Name, (ById $win 'StatusDetails').Current.Name }
function WaitStatus($win, $pattern, $sec) { $sw = [Diagnostics.Stopwatch]::StartNew(); while ($sw.Elapsed.TotalSeconds -lt $sec) { $s = Status $win; if ($s -match $pattern) { return $s }; Start-Sleep -Milliseconds 500 }; throw "timeout waiting for '$pattern'; last: $(Status $win)" }

$prompt = 'How many ordered triples (a, b, c) of positive integers satisfy a*b*c = 2^6 * 3^4 * 5^2 with a <= b <= c? Work it out carefully and give the final number.'
$p = Start-Process 'F:\InferenceLab\InferenceLab.exe' -PassThru; Start-Sleep 6; $p.Refresh(); $win = $A::FromHandle($p.MainWindowHandle)

foreach ($r in 'Qwen*Gyro-S', 'Ternary*Bonsai*', 'Inkling*Q3', 'Inkling*Q4') {
    PickCombo $win 'ThinkingPicker' 'High'; SelectItem (Row $win $r); Start-Sleep -Milliseconds 300
    "Max enabled for ${r}: $(MaxEnabled $win)"
}
foreach ($c in @(@('Inkling*Q3', 'ninfer-serve', '--default-thinking-budget 24576'), @('Inkling*Q4', 'llama-server', '--reasoning-budget 24576'))) {
    $row, $proc, $flag = $c
    SelectItem (Row $win $row); Start-Sleep -Milliseconds 300
    PickCombo $win 'ContextPicker' '64K'; PickCombo $win 'ThinkingPicker' 'Max'
    Invoke (ById $win 'StartButton')
    try {
        "=== $row : $(WaitStatus $win '^Running' 240)"
        $cmd = (Get-CimInstance Win32_Process -Filter "Name='$proc.exe'").CommandLine
        "engine has '$flag': $($cmd -match [regex]::Escape($flag)) | effort high: $($cmd -match 'reasoning-effort high')"
        $id = (Invoke-RestMethod 'http://127.0.0.1:8080/v1/models').data[0].id
        $body = @{ model = $id; messages = @(@{ role = 'user'; content = $prompt }); max_tokens = 30000; stream = $false } | ConvertTo-Json -Depth 5
        $sw = [Diagnostics.Stopwatch]::StartNew()
        $resp = Invoke-RestMethod 'http://127.0.0.1:8080/v1/chat/completions' -Method Post -ContentType application/json -Body $body -TimeoutSec 1500
        $m = $resp.choices[0].message; $think = "$($m.reasoning_content)$($m.reasoning)"
        $tail = ($m.content -replace '\s+', ' '); $tail = $tail.Substring([Math]::Max(0, $tail.Length - 160))
        "request: $([Math]::Round($sw.Elapsed.TotalSeconds))s | completion_tokens=$($resp.usage.completion_tokens) | reasoning_tokens=$($resp.usage.completion_tokens_details.reasoning_tokens) | reasoningChars=$($think.Length) | finish=$($resp.choices[0].finish_reason)"
        "answer tail: $tail"
    } catch { "=== $row FAIL $_" }
    Invoke (ById $win 'StopButton'); $null = WaitStatus $win '^(Idle|Engine error)' 30; Start-Sleep 2
}
$win.GetCurrentPattern([System.Windows.Automation.WindowPattern]::Pattern).Close()
