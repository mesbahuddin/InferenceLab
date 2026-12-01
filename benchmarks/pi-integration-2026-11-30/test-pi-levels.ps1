# Launcher on Default, thinking chosen in Pi: does each Pi level change how long Inkling and Bonsai think?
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

# Longest thinking text found in any JSON event line (the final message carries the whole block).
function ThinkingChars($lines) {
    $best = 0
    foreach ($l in $lines) {
        if ($l -notmatch '"thinking"') { continue }
        $sum = 0; foreach ($m in [regex]::Matches($l, '"thinking"\s*:\s*"((?:[^"\\]|\\.)*)"')) { $sum += $m.Groups[1].Length }
        if ($sum -gt $best) { $best = $sum }
    }
    $best
}

$pi = Join-Path $env:USERPROFILE '.pi\agent\bin\pi.cmd'
$work = Join-Path $PSScriptRoot 'work'; New-Item -ItemType Directory $work -Force | Out-Null
$prompt = 'How many ordered triples (a, b, c) of positive integers satisfy a*b*c = 2^6 * 3^4 * 5^2 with a <= b <= c? Work it out carefully and give only the final number.'
$p = Start-Process 'F:\InferenceLab\InferenceLab.exe' -PassThru; Start-Sleep 6; $p.Refresh(); $win = $A::FromHandle($p.MainWindowHandle)
$cases = @(@('Inkling*Q3', 'Inkling-2-Mini-UD-Q3_K_XL', @('minimal', 'low', 'high')),
           @('Inkling*Q4', 'Inkling-2-Mini-UD-Q4_K_XL', @('minimal', 'low', 'high')),
           @('Ternary*Bonsai*', 'bonsai-2.5-27b', @('low', 'high')))
foreach ($c in $cases) {
    $row, $id, $levels = $c
    SelectItem (Row $win $row); Start-Sleep -Milliseconds 300
    PickCombo $win 'ContextPicker' '64K'; PickCombo $win 'ThinkingPicker' 'Default'
    Invoke (ById $win 'StartButton')
    try {
        "=== $id : $(WaitStatus $win '^Running' 240)"
        foreach ($lvl in $levels) {
            $sw = [Diagnostics.Stopwatch]::StartNew()
            Push-Location $work
            try { $out = & cmd /c "`"$pi`" --print --mode json --no-session --tools read --model inferencelab-64k/$id --thinking $lvl `"$prompt`" 2>&1" } finally { Pop-Location }
            $text = ($out | Out-String)
            "pi --thinking ${lvl}: $([Math]::Round($sw.Elapsed.TotalSeconds))s | thinkingChars=$(ThinkingChars $out) | says 432: $($text -match '432') | error: $($text -match '"error"|HTTP [45]\d\d')"
        }
    } catch { "=== $id FAIL $_" }
    Invoke (ById $win 'StopButton'); $null = WaitStatus $win '^(Idle|Engine error)' 30; Start-Sleep 2
}
$win.GetCurrentPattern([System.Windows.Automation.WindowPattern]::Pattern).Close()
