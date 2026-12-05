Done. Wrote the full analysis to `answer.md`. Summary of the conclusions:

1. **HFSR = 0x40000000** → only `FORCED` (bit 30): the HardFault was an *escalation*, not intrinsic. **CFSR = 0x00008200** → BFSR byte has `PRECISERR` (bit 9) + `BFARVALID` (bit 15): a precise data bus error at exactly `BFAR = 0x8`, which matches `ldr r3, [r0, #8]` with `R0 = 0`.

2. **Root cause:** `sensor_poll()` was called with a **NULL struct pointer** — the faulting load is `s->cb` at offset 8. The caller is found via the stacked `LR = 0x08001B21` (clear Thumb bit → `0x08001B20`), resolved with the map file / `addr2line`, then unwound further via the stacked SP if needed.

3. **Escalation:** BusFault was not enabled (`SHCSR.BFENAB = 0`), so the core promoted it to HardFault and set `HFSR.FORCED`. The CFSR status is preserved, which is why we can still identify the exact access.

4. **STM32F4 aliasing:** the load at `0x00000008` would **not fault** — it reads the vector table (NMI handler address) from aliased flash. The subsequent indirect call `s->cb(s->id)` jumps into the NMI/default handler with garbage arguments → most likely a silent infinite-loop hang (`Default_Handler: b .`) rather than any fault, making the bug harder to debug, not easier.