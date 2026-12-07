Done. Wrote `answer.md` covering all four parts:

1. **Bit decode** — `HFSR.FORCED` (escalated fault proxy); `CFSR.PRECISERR | BFARVALID` (precise data bus error, BFAR valid = 0x00000008).
2. **Root cause** — `sensor_poll(NULL)`: stacked R0=0, the faulting `ldr r3,[r0,#8]` reads `s->cb` at 0x8. Caller found via stacked LR = 0x08001B21 → call site just below 0x08001B20; disassemble there to trace the NULL argument.
3. **HardFault vs BusFault** — BusFault is disabled by default (`SHCSR.BUSFAULTENA=0`), so the bus error is force-escalated to HardFault; CFSR still records the true fault.
4. **STM32F4 aliasing** — no fault at the load (flash readable at 0x00000000); the garbage callback pointer instead causes silent corruption or a misattributed fault when branched through — strictly worse for debugging. Includes defensive NULL-check code.