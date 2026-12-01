# Starts each InferenceLab profile through the GUI, then drives Pi (print mode) against it.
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

$pi = Join-Path $env:USERPROFILE '.pi\agent\bin\pi.cmd'
$work = Join-Path $PSScriptRoot 'work'; New-Item -ItemType Directory $work -Force | Out-Null
Set-Content (Join-Path $work 'secret.txt') 'The deployment code is PLUM-4417.' -Encoding ascii
Copy-Item (Join-Path $PSScriptRoot '..\engine-update-2026-11-30\test-image.png') (Join-Path $work 'test-image.png') -Force

function RunPi([string]$model, [string]$prompt, [string]$extra = '') {
    $sw = [Diagnostics.Stopwatch]::StartNew()
    Push-Location $work
    try { $out = & cmd /c "`"$pi`" --print --no-session --model $model --tools read $extra `"$prompt`" 2>&1" | Out-String } finally { Pop-Location }
    return @{ Text = ($out -replace '\s+', ' ').Trim(); Sec = [Math]::Round($sw.Elapsed.TotalSeconds, 1) }
}
function Effort([string]$id, [string]$effort) {
    $body = @{ model = $id; messages = @(@{ role = 'user'; content = 'How many times does the letter r appear in strawberry? Answer with the number.' }); max_tokens = 3000; stream = $false; reasoning_effort = $effort } | ConvertTo-Json -Depth 5
    try {
        $r = Invoke-RestMethod 'http://127.0.0.1:8080/v1/chat/completions' -Method Post -ContentType application/json -Body $body -TimeoutSec 300
        $m = $r.choices[0].message; $think = "$($m.reasoning_content)$($m.reasoning)"
        return "ok tokens=$($r.usage.completion_tokens) reasoningChars=$($think.Length)"
    } catch { return "ERROR $($_.Exception.Message)" }
}

$p = Start-Process 'F:\InferenceLab\InferenceLab.exe' -PassThru; Start-Sleep 6; $p.Refresh(); $win = $A::FromHandle($p.MainWindowHandle)
$cases = @(@('Inkling*Q3','Inkling-2-Mini-UD-Q3_K_XL','Low'), @('Inkling*Q4','Inkling-2-Mini-UD-Q4_K_XL','Low'),
           @('Qwen*Gyro-S','qwen3.8-flash-next-gyro-gyro-s','Default'), @('Ternary*Bonsai*','bonsai-2.5-27b','Default'))
foreach ($c in $cases) {
    $row, $id, $think = $c
    SelectItem (Row $win $row); Start-Sleep -Milliseconds 300
    PickCombo $win 'ContextPicker' '64K'; PickCombo $win 'ThinkingPicker' $think
    Invoke (ById $win 'StartButton')
    try {
        $null = WaitStatus $win '^Running' 200
        $served = (Invoke-RestMethod 'http://127.0.0.1:8080/v1/models').data.id -join ','
        "=== $id (served: $served)"
        $t = RunPi "inferencelab-64k/$id" 'Use the read tool to read secret.txt, then reply with only the deployment code it contains.'
        "pi read tool: $($t.Sec)s | correct=$($t.Text -match 'PLUM-4417') | $($t.Text.Substring(0, [Math]::Min(300, $t.Text.Length)))"
        if ($id -eq 'bonsai-2.5-27b') {
            $t = RunPi "inferencelab-64k/$id" 'Use the read tool to open test-image.png. Reply with the number shown and the colour and shape drawn, nothing else.'
            "pi image: $($t.Sec)s | $($t.Text.Substring(0, [Math]::Min(300, $t.Text.Length)))"
        }
        foreach ($e in 'low', 'high') { "reasoning_effort=${e}: $(Effort $id $e)" }
        $t = RunPi "inferencelab-64k/$id" 'Reply with the single word: ready' '--thinking high'
        "pi --thinking high: $($t.Sec)s | $($t.Text.Substring(0, [Math]::Min(200, $t.Text.Length)))"
    } catch { "=== $id FAIL $_" }
    Invoke (ById $win 'StopButton'); $null = WaitStatus $win '^(Idle|Engine error)' 30; Start-Sleep 2
}
$win.GetCurrentPattern([System.Windows.Automation.WindowPattern]::Pattern).Close()
