# Makes Pi easy to start on Windows after the pi.dev installer:
#   1. adds %USERPROFILE%\.pi\agent\bin to the user PATH (the installer doesn't), so `pi` works in new terminals
#      and typed into File Explorer's address bar;
#   2. draws a pi icon (%USERPROFILE%\.pi\agent\pi.ico) and puts a "Pi" shortcut on the desktop (Windows Terminal,
#      starting in the user's home folder);
#   3. adds "Open Pi here" to the right-click menu of folders, folder backgrounds, and drives (HKCU, no admin);
#   4. if Nilesoft Shell replaces the right-click menu, writes %USERPROFILE%\.pi\agent\pi.nss and prints the one
#      admin command that installs it (Nilesoft ignores per-user registry verbs).
# Safe to run again. Run as the normal user, not as administrator.
$ErrorActionPreference = 'Stop'
$agent = Join-Path $env:USERPROFILE '.pi\agent'
$bin = Join-Path $agent 'bin'
$piCmd = Join-Path $bin 'pi.cmd'
if (-not (Test-Path $piCmd)) { throw "Pi isn't installed: $piCmd is missing. Install it from https://pi.dev first." }
$wt = Join-Path $env:LOCALAPPDATA 'Microsoft\WindowsApps\wt.exe'
if (-not (Test-Path $wt)) { throw "Windows Terminal (wt.exe) is missing. Install it from the Microsoft Store first." }

# 1. PATH
$userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
if (($userPath -split ';') -notcontains $bin) {
    [Environment]::SetEnvironmentVariable('Path', ($userPath.TrimEnd(';') + ';' + $bin), 'User')
    "PATH: added $bin (open a new terminal to use it)"
} else { "PATH: already has $bin" }

# 2. Icon: orange pi on a dark rounded square, PNG frames 16-256 px in one .ico
Add-Type -AssemblyName System.Drawing
$ico = Join-Path $agent 'pi.ico'
$frames = @()
foreach ($s in 16, 24, 32, 48, 64, 128, 256) {
    $bmp = New-Object Drawing.Bitmap $s, $s; $g = [Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = 'AntiAlias'; $g.TextRenderingHint = 'AntiAliasGridFit'
    $r = [Math]::Max(2, [int]($s * 0.22)); $d = 2 * $r; $w = $s - 1
    $path = New-Object Drawing.Drawing2D.GraphicsPath
    $path.AddArc(0, 0, $d, $d, 180, 90); $path.AddArc($w - $d, 0, $d, $d, 270, 90)
    $path.AddArc($w - $d, $w - $d, $d, $d, 0, 90); $path.AddArc(0, $w - $d, $d, $d, 90, 90); $path.CloseFigure()
    $g.FillPath((New-Object Drawing.SolidBrush ([Drawing.Color]::FromArgb(255, 24, 28, 38))), $path)
    $font = New-Object Drawing.Font 'Cambria Math', ([single]($s * 0.78)), ([Drawing.FontStyle]::Bold), ([Drawing.GraphicsUnit]::Pixel)
    $fmt = New-Object Drawing.StringFormat; $fmt.Alignment = 'Center'; $fmt.LineAlignment = 'Center'
    $g.DrawString([string][char]0x03C0, $font, (New-Object Drawing.SolidBrush ([Drawing.Color]::FromArgb(255, 255, 184, 77))),
        (New-Object Drawing.RectangleF 0, ([single]($s * 0.07)), $s, $s), $fmt)
    $ms = New-Object IO.MemoryStream; $bmp.Save($ms, [Drawing.Imaging.ImageFormat]::Png)
    $frames += , @($s, $ms.ToArray()); $g.Dispose(); $bmp.Dispose()
}
$out = New-Object IO.MemoryStream; $bw = New-Object IO.BinaryWriter $out
$bw.Write([uint16]0); $bw.Write([uint16]1); $bw.Write([uint16]$frames.Count)
$offset = 6 + 16 * $frames.Count
foreach ($f in $frames) {
    $dim = if ($f[0] -ge 256) { 0 } else { $f[0] }
    $bw.Write([byte]$dim); $bw.Write([byte]$dim); $bw.Write([byte]0); $bw.Write([byte]0)
    $bw.Write([uint16]1); $bw.Write([uint16]32); $bw.Write([uint32]$f[1].Length); $bw.Write([uint32]$offset); $offset += $f[1].Length
}
foreach ($f in $frames) { $bw.Write($f[1]) }
[IO.File]::WriteAllBytes($ico, $out.ToArray()); "Icon: $ico"

# Desktop shortcut (the Desktop folder may be redirected to OneDrive)
$lnk = Join-Path ([Environment]::GetFolderPath('Desktop')) 'Pi.lnk'
$sc = (New-Object -ComObject WScript.Shell).CreateShortcut($lnk)
$sc.TargetPath = $wt; $sc.Arguments = "--title Pi -d `"$env:USERPROFILE`" `"$piCmd`""
$sc.WorkingDirectory = $env:USERPROFILE; $sc.IconLocation = "$ico,0"; $sc.Description = 'Pi coding agent'; $sc.Save()
"Shortcut: $lnk"

# 3. Standard right-click menu (HKCU only)
foreach ($k in 'Directory\shell', 'Directory\Background\shell', 'Drive\shell') {
    $key = "HKCU:\Software\Classes\$k\OpenPiHere"
    New-Item -Path "$key\command" -Force | Out-Null
    Set-ItemProperty $key -Name '(default)' -Value 'Open Pi here'
    Set-ItemProperty $key -Name 'Icon' -Value $ico
    Set-ItemProperty "$key\command" -Name '(default)' -Value "`"$wt`" --title Pi -d `"%V`" `"$piCmd`""
}
'Menu: "Open Pi here" registered for folders, folder backgrounds, and drives'

# 4. Nilesoft Shell
$nilesoft = 'C:\Program Files\Nilesoft Shell'
if (Test-Path (Join-Path $nilesoft 'shell.nss')) {
    $nss = Join-Path $agent 'pi.nss'
    $text = @"
// Nilesoft Shell: "Open Pi here" for folders, drives, and the empty space inside a folder.
item(type='dir|drive|back.dir|back.drive' title='Open Pi here' image='$ico'
	cmd='wt.exe' args='--title Pi -d "@sel.path\." "$piCmd"')
"@
    [IO.File]::WriteAllText($nss, $text.Replace("`r`n", "`n") + "`n", (New-Object Text.UTF8Encoding $false))
    $installed = (Test-Path (Join-Path $nilesoft 'imports\pi.nss')) -and
                 (Select-String -Path (Join-Path $nilesoft 'shell.nss') -Pattern "imports/pi.nss" -Quiet)
    if ($installed) { 'Nilesoft: pi.nss already installed (rerun the admin command below only if you changed it)' }
    else { 'Nilesoft Shell replaces the right-click menu and ignores the registry entry. In an ADMIN PowerShell, run:' }
    "  Copy-Item '$nss' '$nilesoft\imports\pi.nss' -Force; if (-not (Select-String -Path '$nilesoft\shell.nss' -Pattern 'imports/pi.nss' -Quiet)) { Add-Content '$nilesoft\shell.nss' `"``nimport 'imports/pi.nss'`" }"
    '  Then restart Windows Explorer (Task Manager > Windows Explorer > Restart) or sign out and in.'
}
