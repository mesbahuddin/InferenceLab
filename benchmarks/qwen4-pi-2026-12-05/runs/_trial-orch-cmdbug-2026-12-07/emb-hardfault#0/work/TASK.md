# Task

A Cortex-M4 firmware stops in HardFault_Handler. The fault registers read:
HFSR = 0x40000000, CFSR = 0x00008200, BFAR = 0x20030000, MMFAR = 0x20030000.
Decode them: name every status bit that is set and what it means, say which address register is valid and what the faulting access was, and give the most likely cause on a part with 192 KB of SRAM at 0x20000000.

## What to deliver

Write your answer to `answer.md` (Markdown; put any code in fenced ```c blocks).
