Done. The answer is written to `answer.md`.

Key points:

**HFSR = 0x40000000** → bit 30 only → **VECTTBL** — Hard Fault forced because the vector table was invalid/unreadable (exception could not be taken). `IACCVIOL`/`DEBUGEV`/`FORCED` are all 0.

**CFSR = 0x00008200** → bits **9 and 15**, which are **not defined** in the core ARMv7-M CFSR (defined fault bits are 0 MEMFAULT, 1 BFALIGN, 3 UNALIGNED, 4 UNDEFINSTR, 5 INVSTATE, 6 FPVECNALIGN). So the fault classification is undocumented — no bus/usage fault is recorded.

**BFAR / MMFAR** both read `0x20030000`, but bit 31 (the valid flag on both registers) is **0 in both** → neither is valid; the raw address cannot be trusted. (On a plain Cortex-M4 without an MMU, MMFAR would essentially never be valid anyway.)

**Most likely cause** — 192 KB SRAM spans `0x20000000–0x2002FFFF`, so `0x20030000` is the first byte past the end of SRAM. The faulting access is the exception vector fetch failing because a pointer (e.g. `VTOR`/vector-table pointer, or an out-of-bounds buffer/stack pointer) points at/ past `0x20030000` — the vector table can't be read, the Hard Fault is forced, and neither address register records a trustworthy faulting address.