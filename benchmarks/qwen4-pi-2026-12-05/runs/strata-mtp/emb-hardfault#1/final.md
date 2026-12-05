Done. The answer is in `answer.md`. Summary of the decode:

- **HFSR = 0x40000000** → only `FORCED` (bit 30): a configurable fault (BusFault/MemManage) escalated to HardFault, so the real cause is in CFSR.
- **CFSR = 0x00008200** → BFSR = 0x82: `PRECISERR` (bit 9, precise bus error) and `BFARVALID` (bit 15, BFAR holds the faulting address). MMFSR and UFSR are both 0 — no MemManage or UsageFault.
- **BFAR = 0x20030000 is the valid register**; MMFAR must be ignored since `MMARVALID` is clear. The fault was a precise load/store to 0x20030000.
- **Likely cause:** 192 KB SRAM at 0x20000000 spans `0x20000000–0x2002FFFF`, so 0x20030000 is exactly the first byte past the end of RAM — an off-by-one overrun (array/buffer past the end of SRAM, or stack growth past the top of RAM) hitting unmapped bus space. The stacked PC/LR will identify the exact instruction.