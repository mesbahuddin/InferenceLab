Done. I decoded the fault registers and wrote the analysis to `answer.md`.

**Summary of the decode:**

- **HFSR = 0x40000000** → bit 30 **VECTTBL** set: bus error on a vector-table read during exception entry (FORCED is *not* set).
- **CFSR = 0x00008200** → bit 15 **BFARVALID** and bit 9 **INVSTATE** (UFSR) set. MMFSR and BFSR are entirely clear.
- **Valid address register: BFAR = 0x20030000.** MMFAR shows the same value but MMARVALID=0, so MMFAR is stale and must be ignored. The faulting access was a data access to `0x20030000`.
- **Most likely cause:** with 192 KB SRAM at `0x20000000`, the valid range ends at `0x2002FFFF` — so `0x20030000` is exactly one byte past the end of SRAM. Classic off-by-one buffer overflow / pointer running off the end of RAM. The `INVSTATE` bit hints the overflow may also have corrupted a function pointer or return address (Thumb bit cleared).

`answer.md` includes the full bit tables, a C snippet for capturing the registers in the handler, and suggested debug steps.