# Cortex-M4 HardFault decode

Given register contents:

| Register | Value      |
|----------|------------|
| HFSR     | 0x40000000 |
| CFSR     | 0x00008200 |
| BFAR     | 0x20030000 |
| MMFAR    | 0x20030000 |

## HFSR = 0x40000000

| Bit | Value | Meaning |
|-----|-------|---------|
| 30  | set   | **DEBUGEVT** — the HardFault was triggered by a debug event (e.g. debugger-forced fault / debug-triggered halt) |
| 31  | clear | FORCED — not forced by an exception entry or by writing the FORCED bit |
| 0–29| clear | IACCVIOL / IACCVIOLACT / PRECISERR / IMPRECISERR / IMPRECIS / PRECISERRACT / ICACHEERR / ICACHEERRACT / … all clear |

The only set HFSR flag is **bit 30 (DEBUGEVT)**.

## CFSR = 0x00008200

Binary: `1000 0010 0000 0000`

| Bit | Value | Meaning (Cortex-M4 / ARMv7-M) |
|-----|-------|----------------------------------|
| 9   | set   | **reserved** (CFSR defines bits 0–6 only) |
| 15  | set   | **reserved** |
| 0   | clear | MMARVALID — memory-management fault address valid |
| 1   | clear | MSTKERR — MemManage stack error |
| 2   | clear | MLSPERR — MemManage low-order stack-pointer error |
| 3   | clear | BFARVALID — bus-fault address valid |
| 4   | clear | UNSTKERR — stack unbalancing |
| 5   | clear | UNALIGNED — unaligned memory access |
| 6   | clear | DIVBYZERO — divide by zero |

Two bits are set — **bit 9 (0x00000200) and bit 15 (0x00008000)** — but neither is a defined status flag in the Cortex-M4 `CFSR` (only bits 0–6 are defined; bits 7–31 are reserved). They must not be interpreted as fault flags. Setting of reserved bits is abnormal: the CFSR flags (and in particular the two address-valid bits) are simply **clear**.

```c
// Excerpt: what a careful handler would print
#define HFSR_DEBUGEVT (1u << 30)
#define CFSR_MMARVALID (1u << 0)
#define CFSR_BFARVALID (1u << 3)

uint32_t hfsr = ...;
uint32_t cfsr = ...;
printf("HFSR = 0x%08lx  DEBUGEVT=%d FORCED=%d\n",
       (unsigned long)hfsr,
       !!(hfsr & HFSR_DEBUGEVT), !!(hfsr & (1u << 31)));
printf("CFSR = 0x%08lx  MMARVALID=%d BFARVALID=%d  (bits 9/15 set = reserved)\n",
       (unsigned long)cfsr, !!(cfsr & CFSR_MMARVALID), !!(cfsr & CFSR_BFARVALID));
```

## Which address register is valid?

**Neither.** Both `MMARVALID` (CFSR bit 0) and `BFARVALID` (CFSR bit 3) are clear, so the contents of `MMFAR` (0x20030000) and `BFAR` (0x20030000) are **not guaranteed valid** — they are stale/unspecified values. Only one of the two registers would typically be populated, and here both read the same address with neither valid bit set, which is anomalous. Do not trust either address.

## What was the faulting access?

Best-effort description from the registers: an access to **0x20030000**.

On this part (192 KB SRAM at 0x20000000):

```c
/* 192 KB = 0x30000 bytes */
#define SRAM_BASE 0x20000000u
#define SRAM_END  (SRAM_BASE + 192u * 1024u)   /* = 0x20030000 */
/* valid SRAM: 0x20000000 .. 0x2002FFFF; 0x20030000 is the first byte PAST SRAM */
```

0x20030000 is exactly the first byte beyond the end of the SRAM region (`SRAM_BASE + 0x30000`). So the apparent access was an **out-of-range access at/past the top edge of the SRAM** — e.g. a read/write past the top of the SRAM into the unmapped gap beyond it. However, because neither address-valid flag is set, the exact instruction/width/direction is **not determinable** from these registers; it is not a guaranteed bus- or memory-management fault of a known address.

## Most likely cause

- The fault was **debug-event triggered** (HFSR bit 30, DEBUGEVT) — not a forced hard fault, and the CFSR is essentially empty (only reserved bits set, both address-valid flags clear).
- The apparent faulting address (0x20030000) sits one byte past the end of the 192 KB SRAM, which points to an **out-of-bounds access past the top of the SRAM region**: a buffer/stack/heap overrun at the top edge of SRAM, a pointer that runs past the SRAM limit, or a debug watchpoint/touch at that address.

In short: an out-of-bounds memory access landing at **0x20030000 (just beyond the 192 KB SRAM at 0x20000000–0x2002FFFF)**, surfacing as a HardFault that was **triggered by a debugger event**, with the fault-status registers providing neither a valid MMFAR nor a valid BFAR and only reserved bits set — the hard fault should be treated as a genuine bounds violation (not a forced or cache/precision fault), and the program should be checked for buffer/stack/heap overflow at the top of SRAM.
