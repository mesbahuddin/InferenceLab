Answer written to `answer.md`.

**Decode summary:**

- **HFSR = 0x40000000** → only **bit 30 `VECTTBL`**: bus error on a vector-table read during exception processing. `DEBUGEVT` and `FORCED` are clear, so this wasn't a plain disabled-BusFault escalation record.
- **CFSR = 0x00008200** → fields are `MMFSR=0x00`, `BFSR=0x82`, `UFSR=0x0000`. Set bits: **bit 9 `PRECISERR`** (precise/synchronous data bus error) and **bit 15 `BFARVALID`**. `IBUSERR`, `IMPRECISERR`, and every UFSR bit (`INVSTATE`, `INVPC`, `NOCP`, `UNALIGNED`, `DIVBYZERO`, …) are clear.
- **Valid address register: `BFAR` = 0x20030000.** `MMFAR` is **not** valid (`MMARVALID=0`) — its identical value is stale. The faulting access was a **data load/store**, not an instruction fetch; the stacked PC is the exact offending instruction.
- **Cause:** 192 KB = 0x30000, so SRAM is `0x20000000–0x2002FFFF`; `0x20030000` is exactly one word past the top of RAM (and 4 KB-aligned) — an off-by-one overrun past the last/highest buffer, or a `.bss`+heap+stack image sized for a bigger part.

The file includes the bit tables, a consistency note on the `VECTTBL`/`BFAR` combination, ranked hypotheses, and fenced C/GDB snippets for confirming it (stack-frame extraction, linker-map size check, watchpoint/MPU guard, canary check).