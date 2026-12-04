# Docked Monitor test (2026-12-04): open and close the docked panel, at the screen's right edge, pop out and dock back,
# the remembered mode, and live readings with an engine running (Caveling, 64K, one request). Screenshots go to
# shot-*.png beside this script. Pass -NoEngine to skip the engine part.
param([switch]$NoEngine)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes, System.Drawing, System.Windows.Forms
$A = [System.Windows.Automation.AutomationElement]; $TS = [System.Windows.Automation.TreeScope]
function ById($root, $id) { $root.FindFirst($TS::Descendants, (New-Object System.Windows.Automation.PropertyCondition($A::AutomationIdProperty, $id))) }
function ByName($root, $name) { $root.FindFirst($TS::Descendants, (New-Object System.Windows.Automation.PropertyCondition($A::NameProperty, $name))) }
function Invoke($el) { $el.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke(); Start-Sleep -Milliseconds 700 }
function SelectItem($el) { $el.GetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern).Select() }
function PickCombo($win, $comboId, $text) {
    $c = ById $win $comboId; $c.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern).Expand(); Start-Sleep -Milliseconds 300
    SelectItem (ByName $c $text); $c.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern).Collapse(); Start-Sleep -Milliseconds 200
}
function Status($win) { "{0} | {1}" -f (ById $win 'StatusTitle').Current.Name, (ById $win 'StatusDetails').Current.Name }
function WaitStatus($win, $pattern, $sec) { $sw = [Diagnostics.Stopwatch]::StartNew(); while ($sw.Elapsed.TotalSeconds -lt $sec) { $s = Status $win; if ($s -match $pattern) { return $s }; Start-Sleep -Milliseconds 500 }; throw "timeout waiting for '$pattern'; last: $(Status $win)" }
function Win($procId, $name) { $A::RootElement.FindFirst($TS::Children, (New-Object System.Windows.Automation.AndCondition(
    (New-Object System.Windows.Automation.PropertyCondition($A::ProcessIdProperty, $procId)), (New-Object System.Windows.Automation.PropertyCondition($A::NameProperty, $name))))) }
function Box($el) { $r = $el.Current.BoundingRectangle; "x {0:0} w {1:0} h {2:0}" -f $r.X, $r.Width, $r.Height }
function Headers($root) { ($root.FindAll($TS::Descendants, (New-Object System.Windows.Automation.PropertyCondition($A::ControlTypeProperty, [System.Windows.Automation.ControlType]::HeaderItem))) | % { $_.Current.Name }) -join ', ' }
function Shot($el, $name) {
    $r = $el.Current.BoundingRectangle; $bmp = New-Object System.Drawing.Bitmap ([int]$r.Width), ([int]$r.Height)
    $g = [System.Drawing.Graphics]::FromImage($bmp); $g.CopyFromScreen([int]$r.X, [int]$r.Y, 0, 0, $bmp.Size); $g.Dispose()
    $bmp.Save((Join-Path $PSScriptRoot "shot-$name.png")); $bmp.Dispose()
}
function Set-WinPos($win, $x, $y) { $win.GetCurrentPattern([System.Windows.Automation.TransformPattern]::Pattern).Move($x, $y); Start-Sleep -Milliseconds 400 }
function Check($ok, $what) { if ($ok) { "  PASS $what" } else { "  FAIL $what"; $script:failed++ } }
$failed = 0

$settings = Join-Path $env:LOCALAPPDATA 'InferenceLab\settings.json'
if (Test-Path $settings) { Copy-Item $settings "$settings.test-backup" -Force; Remove-Item $settings }
# The launcher starts with the Monitor docked (804 px); the test closes it and narrows the panel to 620 px so it can
# check the window growing and the compact layout.
New-Item -ItemType Directory -Force (Split-Path $settings) | Out-Null
Set-Content $settings '{ "MonitorMode": "docked", "MonitorWidth": 620 }' -Encoding utf8
$p = Start-Process 'F:\InferenceLab\InferenceLab.exe' -PassThru; Start-Sleep 6; $p.Refresh(); $win = Win $p.Id 'InferenceLab'
Check ((ById $win 'MonitorView') -ne $null) 'launcher starts with the Monitor docked'
Invoke (ById $win 'MonitorButton')
Set-WinPos $win 200 60
$w0 = $win.Current.BoundingRectangle.Width; $x0 = $win.Current.BoundingRectangle.X
"start: $(Box $win)"

"1. Monitor opens docked by default"
Invoke (ById $win 'MonitorButton'); $view = ById $win 'MonitorView'
Check ($view -ne $null) 'MonitorView is inside the main window'
Check ((ById $win 'DockButton').Current.Name -match 'Pop') "header button reads '$((ById $win 'DockButton').Current.Name)'"
$w1 = $win.Current.BoundingRectangle.Width; "  docked: $(Box $win), panel $(Box $view)"
Check ([math]::Abs($w1 - $w0 - 626) -lt 4) "window grew by $([math]::Round($w1 - $w0)) (expected 626)"
"  request columns (compact): $(Headers $view)"
Check ((Headers $view) -notmatch 'Draft') 'compact layout hides Draft and Total'
Shot $win 'docked-idle'

"2. Monitor again closes the panel"
Invoke (ById $win 'MonitorButton')
Check ((ById $win 'MonitorView') -eq $null) 'panel gone'
Check ([math]::Abs($win.Current.BoundingRectangle.Width - $w0) -lt 2) "width back to $([math]::Round($win.Current.BoundingRectangle.Width))"

"3. At the right screen edge the window shifts left, then moves back"
$work = [System.Windows.Forms.Screen]::PrimaryScreen.WorkingArea
Set-WinPos $win ($work.Right - $w0 - 20) 60; $xr = $win.Current.BoundingRectangle.X
Invoke (ById $win 'MonitorButton'); $r = $win.Current.BoundingRectangle
"  docked at edge: $(Box $win) (work area right $($work.Right))"
Check ($r.Right -le $work.Right + 8) 'window stays on screen'
Invoke (ById $win 'MonitorButton')
Check ([math]::Abs($win.Current.BoundingRectangle.X - $xr) -lt 2) "left edge restored to $([math]::Round($win.Current.BoundingRectangle.X))"
Set-WinPos $win 200 60

"4. Pop out, then Dock"
Invoke (ById $win 'MonitorButton'); Invoke (ById $win 'DockButton')
$mon = Win $p.Id 'InferenceLab Monitor'
Check ($mon -ne $null -and (ById $mon 'MonitorView') -ne $null) 'Monitor window opened with the view'
Check ((ById $win 'MonitorView') -eq $null -and [math]::Abs($win.Current.BoundingRectangle.Width - $w0) -lt 2) 'main window back to its own width'
"  window columns (full): $(Headers $mon)"
Check ((Headers $mon) -match 'Draft') 'full layout shows all columns'
Shot $mon 'window-idle'
"  settings.json: $((Get-Content $settings -Raw) -replace '\s+', ' ')"
$mon.GetCurrentPattern([System.Windows.Automation.WindowPattern]::Pattern).Close(); Start-Sleep -Milliseconds 600
Invoke (ById $win 'MonitorButton'); $mon = Win $p.Id 'InferenceLab Monitor'
Check ($mon -ne $null) 'Monitor button reopens the window (mode remembered)'
Invoke (ById $mon 'DockButton')
Check ((Win $p.Id 'InferenceLab Monitor') -eq $null -and (ById $win 'MonitorView') -ne $null) 'Dock moves it back beside the launcher'
"  settings.json: $((Get-Content $settings -Raw) -replace '\s+', ' ')"

"4b. Overlay double-click opens the docked Monitor and brings the launcher back"
Add-Type -Namespace Native -Name Mouse -MemberDefinition '[DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y); [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint x, uint y, uint d, IntPtr e);'
Invoke (ById $win 'OverlayButton'); $overlay = $A::RootElement.FindAll($TS::Children, (New-Object System.Windows.Automation.PropertyCondition($A::ProcessIdProperty, $p.Id))) | ? { $_.Current.Name -eq 'InferenceLab Overlay' } | Select-Object -First 1
Check ($overlay -ne $null) "overlay open ($($overlay.Current.Name))"
Invoke (ById $win 'MonitorButton')
$win.GetCurrentPattern([System.Windows.Automation.WindowPattern]::Pattern).SetWindowVisualState('Minimized'); Start-Sleep 1
$r = $overlay.Current.BoundingRectangle; [Native.Mouse]::SetCursorPos([int]($r.X + $r.Width / 2), [int]($r.Y + $r.Height / 2))
foreach ($i in 1..2) { [Native.Mouse]::mouse_event(2, 0, 0, 0, [IntPtr]::Zero); [Native.Mouse]::mouse_event(4, 0, 0, 0, [IntPtr]::Zero); Start-Sleep -Milliseconds 80 }
Start-Sleep 1
$state = $win.GetCurrentPattern([System.Windows.Automation.WindowPattern]::Pattern).Current.WindowVisualState
Check ($state -eq 'Normal' -and (ById $win 'MonitorView') -ne $null) "launcher $state with the Monitor docked"
Invoke (ById $win 'OverlayButton')

if (-not $NoEngine) {
    "5. Live readings while an engine runs (Caveling, 64K)"
    $row = (ById $win 'ModelPicker').FindAll($TS::Children, [System.Windows.Automation.Condition]::TrueCondition) | ? { $_.Current.Name -like 'Caveling*' } | Select-Object -First 1
    SelectItem $row; PickCombo $win 'ContextPicker' '64K'; PickCombo $win 'ThinkingPicker' 'Default'
    Invoke (ById $win 'StartButton'); "  $(WaitStatus $win '^Running' 300)"
    $body = '{"model":"Caveling-2-Mini-Q4_K_M","messages":[{"role":"user","content":"Write a Python function that reverses a linked list, with a short docstring."}],"max_tokens":600,"stream":true}'
    $job = Start-Job { param($b) $b | curl.exe -s -N http://127.0.0.1:8080/v1/chat/completions -H 'Content-Type: application/json' -d '@-' | Out-Null } -ArgumentList $body
    Start-Sleep 5; Shot $win 'docked-live'
    Wait-Job $job -Timeout 120 | Out-Null; Start-Sleep 3
    $view = ById $win 'MonitorView'
    $texts = ($view.FindAll($TS::Descendants, (New-Object System.Windows.Automation.PropertyCondition($A::ControlTypeProperty, [System.Windows.Automation.ControlType]::Text))) | % { $_.Current.Name } | ? { $_ }) -join ' | '
    Check ($texts -match 'Last request: [\d,]+ tokens') 'last request summary shown'
    Check ($texts -match 'KV cache in use') 'engine card shown'
    Shot $win 'docked-after'
    Invoke (ById $win 'StopButton'); "  $(WaitStatus $win '^(Idle|Engine error)' 60)"
}

Invoke (ById $win 'MonitorButton')
$win.GetCurrentPattern([System.Windows.Automation.WindowPattern]::Pattern).Close(); Start-Sleep 2
if (Test-Path "$settings.test-backup") { Move-Item "$settings.test-backup" $settings -Force } elseif (Test-Path $settings) { Remove-Item $settings }
"failed: $failed"
