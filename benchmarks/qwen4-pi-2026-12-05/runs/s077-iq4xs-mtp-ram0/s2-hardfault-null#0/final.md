Done. Wrote `answer.md` with the full analysis:

1. **Bit decoding** — HFSR only `FORCED` (bit 30); CFSR = `PRECISERR` (bit 9) + `BFARVALID` (bit 15), i.e., a precise data bus fault at the valid address in BFAR.
2. **Root cause** — `sensor_poll()` called with a NULL `sensor_t *`; `ldr r3, [r0, #8]` with stacked R0=0 reads the `cb` member at offset 0x8 = BFAR = 0x8. Caller found via stacked LR: `0x08001B21 & ~1 = 0x08001B20`, then disassemble/`addr2line` there to locate the `bl sensor_poll` site.
3. **Escalation** — BusFault wasn't enabled in `SHCSR`, so the fault was forced up to HardFault, exactly what HFSR.FORCED records.
4. **STM32F4 aliasing** — No fault: 0x00000008 aliases flash (normally the reset vector slot), so the load silently succeeds, yielding a wild function pointer / silent misbehavior instead of a diagnosable crash.