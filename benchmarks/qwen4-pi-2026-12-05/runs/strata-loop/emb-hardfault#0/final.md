Done. I decoded the registers and wrote the analysis to `answer.md`:

- **HFSR = 0x40000000**: only **FORCED** (bit 31) — the fault was escalated to HardFault; the real cause is in CFSR.
- **CFSR = 0x00008200**: bits 9 and 15 → **PRECISERR** (BFSR bit 1, precise data bus error) and **BFARVALID** (BFSR bit 7). Nothing set in MMFSR or UFSR, so no MemManage violation and no usage fault.
- **Valid address register**: BFAR = `0x20030000` (BFARVALID=1); MMFAR is invalid (MMARVALID clear) and must be ignored. The faulting access was a **precise data read/write** to that address.
- **Likely cause**: with 192 KB SRAM at `0x20000000`, valid RAM ends at `0x2002FFFF`, so `0x20030000` is exactly the first word past the end of SRAM — unmapped, hence the bus error. Classic **buffer/array overrun (or stack overflow) walking off the top of RAM**; the stacked PC points at the exact offending instruction.

`answer.md` also includes a small C decoder snippet.