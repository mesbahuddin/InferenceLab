Written to `answer.md`. Summary of the decode:

- **HFSR = 0x40000000** → only bit 30 set: **DEBUGEVT** (fault triggered by a debugger event). FORCED (bit 31) clear.
- **CFSR = 0x00008200** → bits 15 (0x8000) and 9 (0x0200) set — both are **reserved** in the Cortex-M4 (only bits 0–6 are defined). Crucially **MMARVALID (bit 0) and BFARVALID (bit 3) are both clear** — so neither MMFAR nor BFAR is valid.
- **Address**: both registers read 0x20030000 regardless of the flags; SRAM spans 0x20000000–0x2002FFFF (192 KB), so 0x20030000 is the first byte **past** SRAM → out-of-range access at the top edge.
- **Most likely cause**: out-of-bounds access past the top of the 192 KB SRAM (buffer/stack/heap overrun, invalid pointer, or debugger touch at that address), surfacing as a debug-event-triggered HardFault rather than a hardware fault with valid fault-address registers.