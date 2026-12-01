# Checks the budget finish-up message: when Inkling's thinking hits its budget it must still answer (or call a tool),
# and the falling-sand build that stopped empty at Pi's old 8K medium budget must now produce index.html.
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

# A request whose thinking must hit a 512-token budget: does the reply still carry an answer?
function BudgetHit($model) {
    $body = @{ model = $model; max_tokens = 6000; stream = $false; thinking_budget = 512; thinking_budget_tokens = 512
        messages = @(@{ role = 'user'; content = 'Write a Python function that returns the number of ordered triples (a, b, c) of positive integers with a <= b <= c and a*b*c = n, with an explanation of the method. Plan it thoroughly first.' }) } | ConvertTo-Json -Depth 5
    $r = Invoke-RestMethod 'http://127.0.0.1:8080/v1/chat/completions' -Method Post -ContentType application/json -Body $body -TimeoutSec 600
    $m = $r.choices[0].message; $think = "$($m.reasoning_content)$($m.reasoning)"
    "budget 512: reasoningChars=$($think.Length) | answerChars=$("$($m.content)".Length) | message injected: $($think -match 'finished planning' -or "$($m.content)" -match 'finished planning') | finish=$($r.choices[0].finish_reason)"
}

$pi = Join-Path $env:USERPROFILE '.pi\agent\bin\pi.cmd'
$sand = Join-Path $PSScriptRoot 'work-sand'
Remove-Item $sand -Recurse -Force -EA SilentlyContinue; New-Item -ItemType Directory $sand | Out-Null
Copy-Item 'F:\InferenceLab\benchmarks\prompts\falling-sand-prompt\falling-sand-prompt.md' $sand

$p = Start-Process 'F:\InferenceLab\InferenceLab.exe' -PassThru; Start-Sleep 6; $p.Refresh(); $win = $A::FromHandle($p.MainWindowHandle)
foreach ($c in @(@('Inkling*Q3', 'Inkling-2-Mini-UD-Q3_K_XL', $false), @('Inkling*Q4', 'Inkling-2-Mini-UD-Q4_K_XL', $true))) {
    $row, $id, $build = $c
    SelectItem (Row $win $row); Start-Sleep -Milliseconds 300
    PickCombo $win 'ContextPicker' '64K'; PickCombo $win 'ThinkingPicker' 'Default'
    Invoke (ById $win 'StartButton')
    try {
        "=== $id : $(WaitStatus $win '^Running' 240)"
        BudgetHit $id
        if ($build) {
            $sw = [Diagnostics.Stopwatch]::StartNew()
            Push-Location $sand
            try { $out = & cmd /c "`"$pi`" --print --mode json --no-session --model inferencelab-64k/$id --thinking medium `"read falling-sand-prompt.md and build it as index.html in this folder`" 2>&1" } finally { Pop-Location }
            $text = $out | Out-String
            $turns = @([regex]::Matches($text, '"stopReason"\s*:\s*"(\w+)"') | % { $_.Groups[1].Value })
            $html = Join-Path $sand 'index.html'
            "pi medium build: $([Math]::Round($sw.Elapsed.TotalMinutes, 1)) min | stop reasons: $(($turns | Group-Object | % { "$($_.Name) x$($_.Count)" }) -join ', ') | budget message seen: $($text -match 'finished planning')"
            "index.html written: $(Test-Path $html) | size: $(if (Test-Path $html) { (Get-Item $html).Length } else { 0 }) bytes"
            $out | Set-Content (Join-Path $PSScriptRoot 'budget-finish-pi.jsonl') -Encoding utf8
        }
    } catch { "=== $id FAIL $_" }
    Invoke (ById $win 'StopButton'); $null = WaitStatus $win '^(Idle|Engine error)' 30; Start-Sleep 2
}
$win.GetCurrentPattern([System.Windows.Automation.WindowPattern]::Pattern).Close()
