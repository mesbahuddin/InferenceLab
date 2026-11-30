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
function Listening { [bool](Get-NetTCPConnection -LocalPort 8080 -State Listen -ErrorAction SilentlyContinue) }
function Engines { @(Get-Process llama-server,ninfer-serve,strata -ErrorAction SilentlyContinue | ForEach-Object Name) -join ',' }
function Vram { [int]((nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits).Trim()) }
function OpenGui { $p = Start-Process 'F:\InferenceLab\InferenceLab.exe' -PassThru; $sw = [Diagnostics.Stopwatch]::StartNew()
    while ($sw.Elapsed.TotalSeconds -lt 20) { $p.Refresh(); if ($p.MainWindowHandle -ne 0) { return @($p, $A::FromHandle($p.MainWindowHandle)) }; Start-Sleep -Milliseconds 300 }; throw 'GUI window did not appear' }

$p, $win = OpenGui
Start-Sleep 5; "Detected: " + (ById $win 'DetectedGpuText').Current.Name + " | System: " + (ById $win 'SystemPicker').GetCurrentPattern([System.Windows.Automation.SelectionPattern]::Pattern).Current.GetSelection()[0].Current.Name.Substring(0, 40)
"Profiles listed: " + ((ById $win 'ModelPicker').FindAll($TS::Children, [System.Windows.Automation.Condition]::TrueCondition) | ForEach-Object { $_.Current.Name }) -join ' / '

$cases = @(@('Inkling*Q3','64K','Low'), @('Inkling*Q4','64K','Low'), @('Qwen*Gyro-S','64K','Off'),
           @('Inkling*Q3','128K','Medium'), @('Inkling*Q4','128K','High'), @('Qwen*Gyro-S','128K','Low'),
           @('Ternary*Bonsai*','64K','Off'), @('Ternary*Bonsai*','128K','Default'), @('Ternary*Bonsai*','128K','High'))
foreach ($c in $cases) {
    $name, $ctx, $think = $c
    SelectItem (Row $win $name); Start-Sleep -Milliseconds 300
    $offEnabled = (ById $win 'ThinkingOff').Current.IsEnabled
    PickCombo $win 'ContextPicker' $ctx; PickCombo $win 'ThinkingPicker' $think
    $base = Vram; $sw = [Diagnostics.Stopwatch]::StartNew()
    Invoke (ById $win 'StartButton')
    try {
        $s = WaitStatus $win '^(Running|Engine error)' 200; $ready = [Math]::Round($sw.Elapsed.TotalSeconds,1)
        if ($s -notmatch '^Running') { throw $s }
        $chat = (ById $win 'ChatButton').Current.IsEnabled
        $m = (Invoke-RestMethod 'http://127.0.0.1:8080/v1/models').data[0].id
        $body = @{ model = $m; messages = @(@{ role = 'user'; content = 'What is 17 times 19? Give the number and one short sentence.' }); temperature = 0; max_tokens = 2600; stream = $false } | ConvertTo-Json -Depth 5
        $res = Invoke-RestMethod 'http://127.0.0.1:8080/v1/chat/completions' -Method Post -ContentType application/json -Body $body -TimeoutSec 300
        $ans = ("$($res.choices[0].message.content)" -replace '\s+',' '); $peak = Vram
        $result = "PASS ready=${ready}s chat=$chat offEnabled=$offEnabled tokens=$($res.usage.completion_tokens) finish=$($res.choices[0].finish_reason) correct=$($ans -match '323') peakVRAM=$peak"
    } catch { $result = "FAIL $_" }
    Invoke (ById $win 'StopButton') -ErrorAction SilentlyContinue
    $st = WaitStatus $win '^(Idle|Engine error)' 30; Start-Sleep 2
    "{0} {1} {2}: {3} | stop='{4}' port={5} engines='{6}' vram {7}->{8}" -f $name, $ctx, $think, $result, $st, (Listening), (Engines), $base, (Vram)
}

# Stop while starting
SelectItem (Row $win 'Qwen*Gyro-S'); PickCombo $win 'ContextPicker' '64K'
Invoke (ById $win 'StartButton'); Start-Sleep 4; $mid = Status $win
Invoke (ById $win 'StopButton'); $st = WaitStatus $win '^(Idle|Engine error)' 30; Start-Sleep 2
"Stop while starting: mid='$mid' -> '$st' port=$(Listening) engines='$(Engines)'"

# Close window with a running engine
SelectItem (Row $win 'Inkling*Q3'); PickCombo $win 'ContextPicker' '64K'; PickCombo $win 'ThinkingPicker' 'Low'
Invoke (ById $win 'StartButton'); $null = WaitStatus $win '^Running' 200
$win.GetCurrentPattern([System.Windows.Automation.WindowPattern]::Pattern).Close()
$sw = [Diagnostics.Stopwatch]::StartNew(); while (-not $p.HasExited -and $sw.Elapsed.TotalSeconds -lt 30) { Start-Sleep -Milliseconds 300 }; Start-Sleep 2
"Close while running: guiExited=$($p.HasExited) port=$(Listening) engines='$(Engines)' vram=$(Vram)"
