# Starts the orch-hint-strata-mtp run once the orch-spec-strata-mtp run (PID given) has exited.
param([int]$WaitPid)
Set-Location $PSScriptRoot
Wait-Process -Id $WaitPid -ErrorAction SilentlyContinue
Start-Sleep 10
Get-Process strata, llama-server -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
$env:ORCH_CLAUDE = "$env:LOCALAPPDATA\Claude-Data\claude_pzs8sxrjxfjjc\claude-code\2.1.335\b4d854cb6e07\claude.exe"
$env:ORCH_MODEL = "opus"
python -I run_pi.py --engines orch-hint-strata-mtp *> run-orch-hint.log
