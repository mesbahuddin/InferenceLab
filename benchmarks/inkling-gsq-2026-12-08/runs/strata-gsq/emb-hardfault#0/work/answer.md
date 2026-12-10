# HardFault decode (Cortex-M4, ARMv7-M)

Fault registers:

| Register | Value |
|---|---|
| HFSR | `0x40000000` |
| CFSR | `0x00008200` |
| BFAR | `0x20030000` |
| MMFAR | `0x20030000` |

## HFSR = 0x40000000 → bit 30 only

`0x40000000` = bit 30 alone. Bit 30 is `VECTTBL`.

- `VECTTBL` — Hard Fault forced because the vector table was invalid / unreadable; the CPU could not load a valid exception vector from the vector table.

Everything else in HFSR is 0: `IACCVIOL` (bit 0 — instruction access violation), `DEBUGEV` (bit 1 — debug event) and `FORCED` (bit 31 — forced hard fault) are **not** set.

## CFSR = 0x00008200 → bits 9 and 15

`0x00008200` = bit 9 (`0x0200`) + bit 15 (`0x8000`).

In the core ARMv7-M CFSR the only defined fault bits are:

- bit 0 `MEMFAULT` — MemManage data access fault
- bit 1 `BFALIGN` — memory alignment fault (data access)
- bit 3 `UNALIGNED` — unaligned data access fault
- bit 4 `UNDEFINSTR` — undefined instruction
- bit 5 `INVSTATE` — invalid instruction state
- bit 6 `FPVECNALIGN` — FP unaligned vector access

Bits **9 and 15 are not defined** in the ARMv7-M CFSR (bits 2 and 7–31 are reserved). They therefore carry **no documented fault class**; the register as given does not identify a bus or usage fault (no `MEMFAULT`, `BFALIGN`, `UNALIGNED`, `UNDEFINSTR`, `INVSTATE` or `FPVECNALIGN` is set). The status bits set are undocumented/reserved and should not be interpreted as any specific fault.

## BFAR / MMFAR validity

Both address registers read `0x20030000`. For Cortex-M4:

- bit 31 of `BFAR` — bus-fault address valid flag
- bit 31 of `MMFAR` — MemManage-fault address valid flag

Bit 31 is **0 in both registers**, so **neither BFAR nor MMFAR is valid**. The raw address `0x20030000` must not be trusted as a recorded faulting address. On a plain Cortex-M4 (no MMU), `MMFAR` would never be valid anyway (it is only meaningful for an MMU); a bus fault would be recorded in `BFAR`.

The faulting access the CPU did record is not a trustworthy memory address; the only fault class actually recorded is HFSR `VECTTBL` — i.e. the exception could not be taken because the exception vector could not be obtained from the vector table.

## Address math (192 KB SRAM at 0x20000000)

- SRAM spans `0x20000000` .. `0x2002FFFF` (192 KB = 0x30000 bytes)
- `0x20030000` is the **first address one byte past the end of the SRAM**

## Most likely cause

The firmware faulted because an unreadable / invalid vector table was accessed — the exception could not be taken, forcing the Hard Fault (`HFSR.VECTTBL`). The recorded raw address `0x20030000` is exactly the address just beyond the 192 KB SRAM, which points to a **pointer pointing past the end of the SRAM** (e.g. `VTOR`/vector-table pointer or a stack/buffer pointer set to / grown to an address at or beyond `0x20030000`), or code writing to memory just past the SRAM. The typical origin is boot code or an early-init step setting a bad vector-table pointer, or a buffer/stack overrun reaching the end of the SRAM — the vector fetch then fails, the Hard Fault is forced, and the faulting address is never validly recorded.

In short: bad `VTOR`/vector-table pointer or out-of-bounds access at `0x20030000` (first byte past SRAM) → vector fetch fails → Hard Fault forced with `VECTTBL` set; CFSR bits 9/15 are reserved; neither BFAR nor MMFAR is valid.
