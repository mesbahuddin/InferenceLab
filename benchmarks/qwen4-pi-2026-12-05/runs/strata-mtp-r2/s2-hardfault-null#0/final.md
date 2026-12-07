Done. Wrote `answer.md` with the full analysis:

1. **Register decode** — `HFSR=0x40000000` is only `FORCED` (escalation); `CFSR=0x00008200` is `PRECISERR` (bit 9) + `BFARVALID` (bit 15): a precise data bus error at `BFAR=0x00000008`.
2. **Root cause** — `sensor_poll()` called with `s = NULL` (stacked `R0=0`; faulting `ldr r3,[r0,#8]` is the load of `s->cb`). Caller: mask the Thumb bit off `LR` → `0x08001B20`, disassemble backwards to find the `BL sensor_poll` call site, then walk the stacked frame upward.
3. **HardFault vs BusFault** — BusFault wasn't enabled in `SCB->SHCSR`, so the precise bus fault escalated (exactly what `HFSR.FORCED` records).
4. **STM32F4 alias** — the load would succeed silently (reads flash offset 8), then `s->cb(s->id)` branches to a garbage pointer → likely `INVPC` UsageFault or wild execution crashing later at an unrelated PC — the NULL bug gets masked rather than caught.