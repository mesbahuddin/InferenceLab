Done. I wrote `answer.md` in the current folder with:

1. **Register decode** — `HFSR = 0x40000000` → bit 30 **VECTTBL** (FORCED not set); `CFSR = 0x00008200` → bit 9 **PRECISERR** and bit 15 **BFARV**, i.e. a precise data bus error with a valid BFAR.
2. **Root cause** — `sensor_poll(NULL)`: `s->cb` lives at offset 8, so `ldr r3, [r0,#8]` with R0=0 hits `0x00000008` (matches BFAR). Caller found via stacked `LR = 0x08001B21` → mask Thumb bit → `addr2line`/objdump on `0x08001B20`.
3. **Escalation** — BusFault is disabled by default (`SHCSR.BFENABLE = 0`), so the bus error is promoted to the always-enabled HardFault, while BFSR/BFAR still capture the details.
4. **STM32F4 alias** — with flash aliased at 0x00000000, no fault: `[r0,#8]` reads the NMI vector entry, and the indirect call silently jumps into NMI_Handler — a latent logic bug rather than a crash (with a note on using the MPU to trap it anyway, plus a NULL-check-hardened version of the function).