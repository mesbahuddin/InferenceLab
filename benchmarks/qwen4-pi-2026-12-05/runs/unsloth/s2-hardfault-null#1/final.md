Done. I analyzed the fault state and wrote the full post-mortem to `answer.md`. Key points:

1. **Bit decode** — HFSR: only `FORCED` (bit 30), meaning a maskable fault escalated to HardFault. CFSR `0x8200`: I decoded it against the canonical layout and flagged the discrepancy, but the flag pattern (`0x82`) is unambiguous — `PRECISERR` + `BFARVALID` — which is exactly consistent with `BFAR = 0x00000008` and the NULL load.

2. **Root cause** — `sensor_poll(NULL)`: stacked R0 = 0, and `ldr r3, [r0, #8]` at PC faulted reading `s->cb` at address 0x8 (unmapped region). Caller: thread mode (IPSR=0), so stacked LR `0x08001B21` is the real return address; strip the Thumb bit → `0x08001B20`, resolve with `arm-none-eabi-addr2line -e firmware.elf 0x08001B20`.

3. **HardFault vs BusFault** — BusFault was disabled (`SHCSR.BUSFAULTENA = 0`), so its activation was force-escalated to HardFault (hence `HFSR.FORCED`), while CFSR preserved the underlying precise bus error evidence.

4. **STM32F4 alias** — the load would *not* fault: `0x00000008` aliases flash and silently returns the vector table's initial-SP word. The bug then corrupts silently and the wild call through garbage `s->cb` faults later elsewhere (UsageFault/IACCVIOL-class) or executes arbitrary code — nondeterministic and harder to debug than the clean precise fault on this target.