@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
cd /d "F:/InferenceLab/benchmarks/qwen4-pi-2026-12-05/runs/orch-hint-strata-mtp/s2-dma-uart#1/work/scratch"
cl /nologo /W4 /std:c11 /TC /I. /c ../answer.c