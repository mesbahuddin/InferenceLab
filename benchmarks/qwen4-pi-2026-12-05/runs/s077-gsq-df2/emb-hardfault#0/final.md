Done. I decoded the fault registers and wrote the analysis to `answer.md`.

**Summary of the decode:**

- **HFSR `0x40000000`** → only **bit 30 `VECTTBL`** set (bus fault on vector-table read). `FORCED` (bit 31) is clear, so this is a direct fault, not an escalated configurable fault.
- **CFSR `0x00008200`** → **bit 15 `BFARVALID`** + **bit 9 `PRECISERR`** set (a precise *data* bus fault). `MMFSR`/`UFSR` are zero, `IBUSERR` (bit 8) and `MMARVALID` (bit 6) are clear.
- **Valid address register:** `BFAR` = `0x20030000` (BFARVALID set). `MMFAR` is a decoy — it holds the same value but `MMARVALID` is clear, so it's invalid.
- **Faulting access:** a precise data load/store to `0x20030000`.
- **Likely cause:** `0x20030000` = `0x20000000 + 0x30000` = exactly 192 KB past the SRAM base — the first byte *past* the end of the 192 KB SRAM (valid range ends at `0x2002FFFF`). That's an out-of-bounds/buffer-overrun access into un-backed memory.

The answer includes the bit-by-bit table, the SRAM geometry math, and a small ```c block illustrating the off-by-one overrun pattern.