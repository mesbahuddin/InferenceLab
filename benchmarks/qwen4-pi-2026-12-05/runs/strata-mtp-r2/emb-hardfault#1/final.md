Done. Wrote `answer.md` (in `F:/InferenceLab/.../work/answer.md`).

**Summary of the decode:**

- **HFSR = 0x40000000** → only bit 30, `FORCEDDIS` (FORCED). The HardFault is an *escalation*, not a direct hard fault.
- **CFSR = 0x00008200** → splits as MMFSR = `0x00`, BFSR = `0x82`, UFSR = `0x0000`. Only bus-fault bits set:
  - bit 15 `BFARVALID` — BFAR holds a valid exact address
  - bit 9 `PRECISERR` — precise **data** bus error (bit 8 `IBUSERR` clear ⇒ not an instruction fetch)
  - No usage faults, no MPU faults, no `STKERR`/`UNSTKERR` (so not an exception-stacking failure)
- **Valid address register: BFAR = 0x20030000.** MMFAR shows the same value but `MMARVALID` is clear, so it's stale/meaningless. The fault was a load/store to that address with no slave responding.
- **Most likely cause:** 192 KB = `0x30000`, so SRAM is `0x20000000`–`0x2002FFFF` and `0x20030000` is **exactly one byte past the top of RAM** — a classic off-by-one overrun of a RAM buffer (or stack/heap running past the RAM limit, or a dangling pointer into unmapped space). BusFault escalation happens because `SCB->SHCSR.BUSFAULTENA` is clear (reset default).

The file includes bit tables, the CFSR sub-register accessor snippet, a `HardFault_Handler` sketch that prints BFAR when `PRECISERR` is set, ruled-out causes, and concrete next debugging steps.