Done. The task is a firmware fault-analysis question; I wrote the answer to `answer.md`.

**Key findings:**

1. **Bit decoding** — `HFSR = 0x40000000` → bit 30 **FORCED** (fault escalated to HardFault). `CFSR = 0x00008200` → bit 9 **PRECISERR** + bit 15 **BFARVALID** (a precise bus error at the exact BFAR address).

2. **Root cause** — `sensor_poll(NULL)`: `ldr r3, [r0, #8]` loads the `cb` field (offset 8) from a NULL pointer, reading `0x00000008`, which is unmapped. The caller is found via stacked `LR = 0x08001B21` — mask the Thumb bit → `0x08001B20`, then disassemble/symbolize there.

3. **Escalation** — BusFault is optional (`SHCSR.BUSFAULTENA`); when disabled, the core forces the bus error into HardFault, which is exactly what `HFSR.FORCED` records. (`xPSR = 0x21000000`, IPSR = 0, confirms Thread mode — not a fault-on-exception-return.)

4. **STM32F4** — flash is aliased at `0x00000000`, so address 8 *is* mapped. No fault; instead silent corruption: `cb` reads the NMI vector and `id` reads the initial-SP, so the code silently calls `NMI_Handler` with a bogus argument — the bug becomes invisible.