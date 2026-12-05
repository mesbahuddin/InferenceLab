Done. Answer written to `answer.md`. Summary:

1. **Decoding**
   - `HFSR = 0x40000000` → only **VECTTBL** (bit 30) set; noted that a promoted bus fault normally sets FORCED (bit 1) instead.
   - `CFSR = 0x00008200` → BFSR: **PRECISERR** (bit 9) + **BFARVALID** (bit 15); no MMFSR/UFSR faults. BFAR=0x8 exactly matches `ldr r3, [r0, #8]` with R0=0.

2. **Root cause**: `sensor_poll(NULL)` — NULL `sensor_t*`, `cb` at offset 8 → load from unmapped 0x00000008. Caller found via stacked `LR = 0x08001B21` → real address `0x08001B20` (Thumb bit stripped), resolved with `addr2line`/map file.

3. **HardFault escalation**: BusFault wasn't enabled (`SHCSR.BFEN=0`), so the precise bus error had no handler to go to and was forced into the always-enabled HardFault.

4. **STM32F4 aliasing**: no fault — 0x00000008 maps to flash (NMI vector), so `s->cb` becomes a valid code address and the indirect call silently branches into `NMI_Handler` with a bogus argument: silent control-flow corruption instead of a diagnosable fault.