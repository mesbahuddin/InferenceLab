Done. I analyzed the fault and wrote the full answer to `answer.md`. Summary:

**1. Bit decoding**
- `HFSR = 0x40000000` → bit 30 **FORCED**: a configurable fault was escalated to HardFault because its handler wasn't enabled.
- `CFSR = 0x00008200` → bit 15 **BFARVALID** and bit 9 **PRECISERR**: a precise data bus error with a valid fault address.

**2. Root cause** — NULL pointer. `sensor_poll(NULL)` executes `ldr r3, [r0, #8]` with `R0=0`, faulting at `0x00000008` (matches `BFAR`, and offset 8 is `s->cb` in the struct). The caller is found via the stacked `LR = 0x08001B21` → disassemble at `0x08001B20` (mask Thumb bit) to find the `BL sensor_poll` and trace the NULL argument; unwind further frames via the stacked frame chain if needed.

**3. Escalation** — The fault *was* a BusFault, but `BUSFAULTENA` in `SCB->SHCSR` was clear (default after reset), so per ARMv7-M it escalated to HardFault and set HFSR.FORCED.

**4. STM32F4 alias** — No fault: flash is aliased at 0x00000000, so `[0x00000008]` reads a valid flash word (the NMI vector entry). The load silently succeeds, and the indirect `s->cb()` call branches to garbage — turning the NULL-deref into silent control-flow corruption, often dying later with a misleading UsageFault/HardFault elsewhere.