Done. Answer written to `answer.md`.

Key points:
- **HFSR 0x40000000**: bit 30 = BFSR (BusFault occurred), not a forced fault; bit 31 FORCEFAULT unset.
- **CFSR 0x00008200**: bit 9 = PRECISERR (precise data access); bit 15 is reserved (no architectural meaning) — the actionable bit is the precise data fault.
- **Root cause**: `s == NULL` (R0 = 0, PC at `ldr r3, [r0, #8]`, BFAR = 0x8) — loading `cb` from a null struct pointer. Caller found via stacked LR (0x08001B21): disassemble that address/the call site that targets `sensor_poll` (0x08001A3C).
- **Escalation**: the bus fault escalates to HardFault because the BusFault couldn't be serviced (missing/invalid BusFault path), leaving the fault state in HFSR/CFSR/BFAR — not an IACCVIOL (instruction-fetch) fault.
- **STM32F4 alias**: no fault — flash is aliased at 0x0, so the load succeeds reading the vector table (0x8 = the HardFault vector), and `sensor_poll` calls that garbage function pointer instead; the bug survives but disguises itself as control flow into fault-handler territory rather than a BusFault.