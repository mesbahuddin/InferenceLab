The task is complete. I've written `answer.md` covering all four parts:

1. **HFSR/CFSR bit decode** — HFSR bit 30 (FORCED) shows escalation; CFSR bits 9 (PRECIS) and 15 (BFARVALID) are set in the BusFault status field.

2. **Root cause & caller** — `sensor_poll(NULL)` dereferences the NULL pointer at offset 8 (address 0x00000008 = BFAR). The caller is found by masking the Thumb bit off the stacked LR (0x08001B21 → 0x08001B20) and disassembling/using addr2line.

3. **Escalation to HardFault** — BUSFAULTENA (SHCSR bit 17) is 0 by default, so BusFault escalates to HardFault via the FORCED mechanism.

4. **STM32F4 aliasing** — The bug would *not* fault because 0x00000008 maps to flash (the vector table). Instead, `s->cb` silently gets set to the NMI handler address, and `s->id` reads the initial SP value — producing corrupted control flow without an immediate fault.