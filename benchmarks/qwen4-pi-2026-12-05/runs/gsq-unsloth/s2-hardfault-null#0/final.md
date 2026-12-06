Done. I analyzed the fault registers and wrote the answer to `answer.md`. Summary:

**1. Bit decoding**
- HFSR `0x40000000` = bit 30 **VECTTBL** (bus error during vector-table fetch). Notably, the escalation flag is FORCED = bit 31 (`0x80000000`), which is *not* set — I flagged this discrepancy explicitly, since a typical escalated fault would set FORCED.
- CFSR `0x00008200` = bit 9 **PRECISERR** (precise data bus error, BFSR byte) + bit 15 **BFARVALID** (BFAR = faulting address). MMFSR and UFSR are clean.

**2. Root cause & caller** — `sensor_poll(NULL)`: `cb` lives at offset 8, R0 = 0, BFAR = 0x00000008 = NULL + offsetof(cb). The caller is found via LR = `0x08001B21` (Thumb bit cleared → `0x08001B20`, walk back to the `BL`, map with `addr2line`), plus stack-frame unwinding; xPSR's ISR number 0 confirms we faulted from Thread mode.

**3. Escalation** — `BUSFAULTENA` wasn't set in `SCB->SHCSR`, so the bus fault escalated to HardFault (FORCED path); enabling BusFault would have given a clean diagnostic fault.

**4. STM32F4 alias** — No fault: `0x00000008` aliases to flash offset 8, i.e. the **NMI vector**. The load succeeds and the indirect call jumps to the NMI handler with garbage arguments — silent misbehavior or a later fault at an unrelated PC, which is harder to debug, not better.