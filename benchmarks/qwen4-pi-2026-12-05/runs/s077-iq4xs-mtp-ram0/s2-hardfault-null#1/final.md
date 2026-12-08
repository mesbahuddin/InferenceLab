Done. `answer.md` written in the working folder. Summary of the analysis:

1. **Register decode**
   - `HFSR = 0x40000000`: only `FORCED` (bit 30) set → this HardFault is an *escalated* configurable fault, not the primary one.
   - `CFSR = 0x00008200`: `MMFSR`/`UFSR` clear; `BFSR` has `BFARVALID` (bit 15) + `IBUSERR` (bit 9) → external bus error with a valid faulting address.
   - Cross-check: `ldr r3,[r0,#8]` with stacked `R0 = 0` → access at `0x00000008`, exactly matching `BFAR`.

2. **Root cause**: `sensor_poll(NULL)` — `cb` sits at offset 8 of `sensor_t`, so the NULL deref hits address 8. Caller found via stacked `LR = 0x08001B21` (Thumb bit set → return address `0x08001B20`); disassemble backwards from there to find the `BL` and see how `R0` was zeroed.

3. **Escalation**: `SHCSR.BUSFAULTENA` is clear by default after reset, so the (precise) BusFault was forced up to HardFault — confirmed by `HFSR.FORCED = 1`.

4. **STM32F4 alias**: `0x00000008` is flash word 2 = the **reset vector**. No fault — `cb` becomes the reset handler address, and the indirect call silently re-enters startup, causing a reset loop / state corruption with zero fault evidence — strictly harder to debug than the crash.