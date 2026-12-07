Done. Wrote `answer.md` with the decode:

**HFSR = 0x40000000** → bit 30 **FORCED**: the HardFault is an escalation — the root fault (a BusFault taken during exception processing / with BUSFAULTENA clear) was forced up to HardFault.

**CFSR = 0x00008200** → two BusFault status bits:
- bit 9 **PRECISERR** — precise data bus fault, the faulting instruction is identifiable
- bit 15 **BFARVALID** — BFAR holds the faulting address

**Valid address:** BFAR = 0x20030000. MMFAR's contents are meaningless because MMARVALID (bit 7) is clear — no MemManage fault occurred; the faulting access was a data load/store to 0x20030000.

**Cause:** SRAM spans 0x20000000–0x2002FFFF (192 KB), so 0x20030000 is exactly one byte past the top of RAM — an out-of-bounds data access (buffer overflow, bad pointer, or linker layout error). The answer file includes a small C snippet and guidance for confirming via the stacked PC.