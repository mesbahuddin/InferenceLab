Task complete. I read `TASK.md`, worked through the fault analysis, and wrote the answer to `answer.md` in this folder.

Key conclusions:

1. **HFSR 0x40000000** = `FORCED` (escalated fault). **CFSR 0x00008200** = `BFARVALID` (bit 15) + `PRECISERR` (bit 9) → a precise bus error at BFAR = 0x00000008.
2. **Root cause:** `sensor_poll(NULL)` — the `ldr r3, [r0, #8]` with stacked R0=0 reads NULL+8, matching BFAR exactly. The caller is found from the stacked LR = 0x08001B21 (mask the Thumb bit → 0x08001B20) via `addr2line`/disassembly.
3. **Escalation:** BusFault was disabled (`SHCSR.BFEN = 0`), so the precise bus error escalated to HardFault, recording `HFSR.FORCED`.
4. **STM32F4 alias:** address 0x00000008 reads flash offset 8 = vector-table entry 2 (initial MSP), so `s->cb` becomes a garbage function pointer (a RAM address) and the CPU silently jumps there — no immediate fault, just undefined execution and later misattributed corruption. With `FLASH_CR.FPEC` enabled, the alias read faults just like the original case.