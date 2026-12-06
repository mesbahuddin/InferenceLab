Done. Answer written to `answer.md` in the working folder. Key conclusions:

1. **Register decode**: `HFSR.FORCED` (bit 30) — a fault was escalated to HardFault. `CFSR = 0x8200` = `BFARVALID` (bit 15) + `PRECISERR` (bit 9) — a precisely-attributed bus error, with BFAR = 0x00000008 trustworthy.

2. **Root cause**: `sensor_poll(NULL)` — R0 = 0, and `ldr r3, [r0, #8]` reads `s->cb` at offset 8 = address `0x00000008`, which is unmapped on this part. Caller found from the stacked LR `0x08001B21`: mask the Thumb bit → `0x08001B20`, resolve symbol via map file/objdump.

3. **Why HardFault**: the BusFault exception was never enabled (`SHCSR.BUSFAULTENA = 0`, or at HardFault priority), so the hardware forced it into HardFault, setting `HFSR.FORCED`.

4. **STM32F4 aliasing**: flash at 0x08000000 is mirrored at 0x00000000, so the read at 0x00000008 would *succeed* — pulling the vector-table's initial MSP value as the "callback". The subsequent `BLX` to a garbage SRAM address (halfword-unaligned) then triggers an INVSTATE/INVPC UsageFault → escalated HardFault, with much more confusing, imprecise symptoms instead of a clean precise NULL-deref fault.